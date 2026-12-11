import numpy as np
from PIL import Image

from experiment.steganalysis import chi_square_attack
from experiment.main import embed_bytes, extract_bytes, capacity_bits


# Åbner cover-billedet som et RGB-array
image = np.array(Image.open("experiment/mus.png").convert("RGB"))

# Grundbeskeden er 20 bytes, når den kun indeholder almindelige engelske tegn
secret_message = "cybersecurity is fun" * 1000
payload = secret_message.encode("utf-8")

# Beregner maksimal payload i bytes
max_payload_bytes = capacity_bits(image) // 8

if len(payload) > max_payload_bytes:
    raise ValueError("Beskeden er for stor til billedet")

# Indsætter payloaden i LSB'erne
stego_image = embed_bytes(payload, image)

# Tjekker at beskeden også kan læses korrekt ud igen
extracted_payload = extract_bytes(stego_image)

if extracted_payload != payload:
    raise ValueError("Payload kunne ikke læses korrekt ud igen")

# Chi-square analyserer det nye billede
result = chi_square_attack(stego_image)

print("Message length (bytes):", len(payload))
print("Maximum payload (bytes):", max_payload_bytes)
print("Chi-square statistic:", result["statistic"])
print("Overall p-value:", result["overall_p"])
print("Highest regional p-value:", result["highest_region_p"])
print("Possibly stego?:", result["possibly_stego"])
print(f"Fyldning: {len(payload) / max_payload_bytes * 100:.1f}%")


