import numpy as np

#Python Imaging Library (PIL) bruges til at arbejde med billeder.
from PIL import Image


from experiment.lsb import embed_bytes
from experiment.steganalysis import chi_square_attack


#Vi indsætter vores billede ind
image = np.array(Image.open("experiment/mus.png").convert("RGB"))

#Bagefter, indsætter vi vores hemmelige besked og ganger den med en decimal tal (det betyder bare vores hemmelige besked skrives 10 gange efter hinanden)
secret_message = "cybersecurity is fun" * 2400
payload = secret_message.encode("utf-8")


#Nu skal LSB indsætte beskeden og giver et nyt samling af rgb værdier tilbage
stego_image = embed_bytes(payload, image)

# Chi-square analyserer det nye billede:
result = chi_square_attack(stego_image)

# Her vælger vi, hvilke resultater vi vil gerne se i terminalen:
#Her er forklaringer på hvad linjerne står for:)

# Viser størrelsen på den skjulte besked i bytes.
print("Message length (bytes):", len(payload))

# Viser hvor meget billedets observerede pixelpar afviger fra den forventede, ligelige fordeling mellem lige og ulige farvevær
print("Chi-square-statistic:", result["statistic"])

# Viser p-værdien for hele billedet samlet. En lav værdi betyder, at hele billedet ikke ligner den forventede ligelige fordeling.
print("Overall p-value:", result["overall_p"])

# Viser den højeste p-værdi blandt billedets mindre regioner. En høj værdi kan betyde, at netop dette område er mere LSB-lignende.
print("Highest regional p-value:", result["highest_region_p"])

# Viser p-værdien for hver enkelt region i billedet. Det hjælper med at se, hvilke dele af billedet der muligvis er påvirket af LSB-embedding.
print("P-value for each region:", result["region_probabilities"])


# Viser True, hvis den højeste regions-p-værdi er over den valgte grænse. True betyder "muligvis stego" og er ikke et sikkert bevis.
print("Possibly stego?:", result ["possibly_stego"])



