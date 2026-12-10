import numpy as np
from scipy.stats import chi2

# Grænse, der bruges til en forsigtig vurdering.
# En høj p-værdi betyder ikke bevis for steganografi, men at lige og ulige
# farveværdier er forholdsvis ens fordelt.
CHI_SQUARE_THRESHOLD = 0.05


# Tæller hvor mange gange hver mulig farveværdi fra 0 til 255 forekommer.
# Histogrammet bruges som grundlag for chi-square-beregningen.
def histogram(values: np.ndarray) -> np.ndarray:
    return np.bincount(values.ravel(), minlength=256).astype(np.float64)


# Sammenligner par af farveværdier: 0 og 1, 2 og 3, 4 og 5 osv.
# Ved LSB-embedding bliver værdier i sådanne par ofte mere ens fordelt,
# fordi den sidste bit ændres til enten 0 eller 1.
def chi_square_p(values: np.ndarray) -> tuple[float, float, int]:
    h = histogram(values)
    even = h[0::2]
    # even indeholder antal af 0, 2, 4, ..., 254.
    
    odd = h[1::2]
    # odd indeholder antal af 1, 3, 5, ..., 255.

    expected = (even + odd) / 2.0
    # expected er det antal, vi ville forvente i hver halvdel af et par, hvis de to værdier var lige hyppige.

    mask = expected > 0
    if mask.sum() < 2:
        return 0.0, 0.0, 1
    
    observed_even = even[mask]
    observed_odd = odd[mask]
    exp = expected[mask]

    statistic = float(np.sum(
        ((observed_even - exp) ** 2 / exp) +
        ((observed_odd - exp) ** 2 / exp)))

    df = int(mask.sum()) 
    # Omregner chi-square-statistikken til en p-værdi.

    p = float(1.0 - chi2.cdf(statistic, df))
    return p, statistic, df
    # 


# Flader billedets RGB-værdier ud til én lang række af tal fra 0 til 255.
# Derefter testes både hele billedet og mindre områder af billedet.
def chi_square_attack(image: np.ndarray, n_regions: int = 8) -> dict[str, object]:
    color = np.array(image).astype(np.uint8).ravel()
    overall_p, statistic, df = chi_square_p(color)
# Deler billedets farveværdier i mindre områder og beregner en p-værdi
# for hvert område. Det kan vise, om nogle dele af billedet ser mere
# LSB-påvirkede ud end andre.
    region_ps = [chi_square_p(region)[0] for region in np.array_split(color, n_regions)]
    mean_region_p = float(np.mean(region_ps))
    return {
        "overall_p": overall_p,
        "statistic": statistic,
        "df": df,
        "region_probabilities": region_ps,
        "mean_region_p": mean_region_p,
        "possibly_stego": mean_region_p > CHI_SQUARE_THRESHOLD,
        }