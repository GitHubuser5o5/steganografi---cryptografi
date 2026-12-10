import numpy as np

#Python Imaging Library (PIL) bruges til at arbejde med billeder.
from PIL import Image


from experiment.lsb import embed_bytes
from experiment.steganalysis import chi_square_attack


#Vi indsætter vores billede ind
image = np.array(Image.open("experiment/mus.png").convert("RGB"))
print("Kapacitet i bytes:", (image.size - 32) // 8)


#Bagefter, indsætter vi vores hemmelige besked og ganger den med en decimal tal (det betyder bare vores hemmelige besked skrives 10 gange efter hinanden)
Secret_Message= "cybersecurity is fun" * 2400
payload = Secret_Message.encode("utf-8")


#Nu skal LSB indsætte beskeden og giver et nyt samling af rgb værdier tilbage
stego_image = embed_bytes(payload, image)

# Chi-square analyserer det nye billede:
result = chi_square_attack(stego_image)
 
# Her vælger vi, hvilke resultater vi vil gerne se i terminalen:
print("Beskedens længde i bytes:", len(payload))
print("Chi-square-statistik:", result["statistic"])
print("p-værdi:", result["overall_p"])
print("Er muligvis stego:", result["possibly_stego"])
print("Gennemsnit af 8 omraader:", result["mean_region_p"])
print("Rent billede:", chi_square_attack(image)["mean_region_p"])
print("Rent billede statistik:", chi_square_attack(image)["statistic"])
print(f"Fyldning: {len(payload) / ((image.size - 32) // 8) * 100:.1f}%")