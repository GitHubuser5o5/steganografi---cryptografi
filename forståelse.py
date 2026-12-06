x = 20
print(x, bin(x))

#ændre sidste bit til 0
ryddet = x & 0xFE
print(ryddet, bin(ryddet))

#ændre sidste bit til 1
med_en = ryddet | 1
print(med_en, bin(med_en))

#sidste bit forbliver uændret
med_nul = ryddet | 0
print(med_nul, bin(med_nul))




from PIL import Image
import numpy as np

##billede

#åbner filen
img = Image.open("California_quail.png")

#aflæses som RGB farver så der ikke er gennemsigtighed
img = img.convert("RGB")

#laver billedet om til et array af tal
arr = np.array(img)

print(arr.shape)
print(arr[0,0])
print(arr.dtype)



##teksten encode

#printer beskeden og dens bytes
print()
message = "hi"
msgbytes = message.encode("utf-8")
print(msgbytes)
print(list(msgbytes))

#sætter alle bytes som en lang string
arr_bytes = np.frombuffer(msgbytes, dtype=np.uint8)
print(arr_bytes)

#laver bytes om til bits
bits = np.unpackbits(arr_bytes)
print(bits)


##teksten decode
print()

#tekst til bits
packed = np.packbits(bits)
print(packed)

#bites til bytes
raw = packed.tobytes()
print(raw)

#bytes til string
text = raw.decode("utf-8")
print(text)


def embed_bits(img, text):
    #Step 1: Billedet kan betragtes som et 3D-array til at starte med (antals pixels i højden, antal pixels i bredden, 3 farvekanaler/RGB)
    # reshape(-1) Laver det 3 dimensionelle array om til et 1 dimensionelt array. 
    # f.eks (R0,G0,B0,R1,G1,B1..osv)
    flat_img_array = rgb_img_to_array(img).reshape(-1)

    #Step 2: Lav beskeden om til et array af bits, f.eks. "hi" bliver til 
    # [0,1,1,0,1,0,0,0,  0,1,1,0,1,0,0,1]
    text_bits = text_to_bits(text)
  
    # Step 3: Gem antallet af bits i n.
    # n bestemmer hvor mange kanalværdier vi skal ændre.
    # Resten af billedet røres ikke.
    n = len(text_bits)
   

    # Step 4. Tag de første n kanalværdier ud (slicing)
    # Det er KANALVÆRDIER, ikke hele pixels: (3 kanalværdier = 1 pixel).
    # Slicing giver en VIEW: Den peger ind i flat_img_array uden at kopiere.  
    valgte_pixels = flat_img_array[:n]
   

    # Step 5: Nustil den sidste bit (LSB).
    # Bitvis-AND operator bruges til at rydde LSB i valgte pixels.
    # Eksempel:
      #10011011   (Værdi: 155)
      #11111110   (Masken 0xFE(hexadecimal): 254)
      #----------
      # 10011010   (Resultat: 154 -> gemmes i ryddet_lsb_pixels)
      # Det vil sige at den tvinger den sidste bit til 0, hvilket gør det muligt at gemme vores tekstbit i LSB.
    ryddet_lsb_pixels = valgte_pixels & 0xFE

    # Step 6: Sæt beskedens bits ind på de ryddede pladser.
    # Bit-OR operator: Resultatet er 1 hvis mindst én af de to bits er 1.
    # Fordi LSB er 0 i forvejen, bliver den sidste bit præcis lig beskedbitten.
    nyt = ryddet_lsb_pixels | text_bits

    # Step 7: Skriv de ændrede værdier tilbage i de første n pladser.
    # Her kopierede de nye værdier ind i det flade array.
    flat_img_array[:n] = nyt

    # Step 8: Form arrayet tilbage til (højde, bredde, 3) så det igen
    # kan laves om til et billede. Her kaldes rgb_img_to_array(img).shape,
    # som er billedes oprindelige form.
    return flat_img_array.reshape(rgb_img_to_array(img).shape)
  
