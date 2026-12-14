import numpy as np

#Python Imaging Library (PIL) bruges til at arbejde med billeder.
from PIL import Image


#Hjælpefunktioner
def text_to_bits(text):
    #Lav tekst om til et array af bits
    text_in_bytes = text.encode("utf-8")
    text_byte_array = np.frombuffer(text_in_bytes, dtype=np.uint8)
    return np.unpackbits(text_byte_array)


def rgb_img_to_array(img):
    #Konverterer billedet til array, kun med RGB
    img = img.convert("RGB")
    return np.array(img)

# Gemmer det nye billede med den indlejrede besked
def save_embedded_img(new_img):
    result = Image.fromarray(new_img)
    result.save("result.png")
    return 1

def capacity_bits(image: np.ndarray) -> int:
    return int(np.asarray(image).size - HEADER_BITS)


# Gemmer beskedens længde i de første 32 LSB'er
HEADER_BITS = 32


def bytes_to_bits(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, dtype=np.uint8)
    return np.unpackbits(arr)


def bits_to_bytes(bits: np.ndarray) -> bytes:
    return np.packbits(bits.astype(np.uint8)).tobytes()


def int_to_bits(value: int, n_bits: int) -> np.ndarray:
    return np.array(
        [(value >> (n_bits - 1 - i)) & 1 for i in range(n_bits)],
        dtype=np.uint8
    )


def bits_to_int(bits: np.ndarray) -> int:
    value = 0

    for bit in bits:
        value = (value << 1) | int(bit)

    return value



def embed_bytes(data: bytes, image: np.ndarray) -> np.ndarray:
    img = np.asarray(image, dtype=np.uint8)

    # Header = Hvor lang beskeden er.
    header_bits = int_to_bits(len(data), HEADER_BITS)
    bits = np.concatenate([header_bits, bytes_to_bits(data)])

    if bits.size > img.size:
        raise ValueError("Image is too small for this payload")

    flat = img.reshape(-1).copy()
    flat[:bits.size] = (flat[:bits.size] & 0xFE) | bits

    return flat.reshape(img.shape)


def extract_bytes(image: np.ndarray) -> bytes:
    img = np.asarray(image, dtype=np.uint8)
    lsb = img.reshape(-1) & 1

    length = bits_to_int(lsb[:HEADER_BITS])
    end = HEADER_BITS + length * 8

    if end > lsb.size:
        raise ValueError("Declared payload is larger than the image")

    return bits_to_bytes(lsb[HEADER_BITS:end])



# test box
if __name__ == "__main__":
    text = input("Skriv din hemmelige besked:")
    
    img_mus = Image.open("mus.png")
    img_array_mus = rgb_img_to_array(img_mus)

    print("Billedets form:", img_array_mus.shape)
    print("Tekst som bits:", text_to_bits(text))

    
    # Vigtigt: Brug den nye funktion med header
    new_img_stego = embed_bytes(text.encode("utf-8"), img_array_mus)
    save_embedded_img(new_img_stego)

    # Åbn det færdige stego-billede og læs beskeden ud igen
    result_array = rgb_img_to_array(Image.open("result.png"))
    hidden_message = extract_bytes(result_array).decode("utf-8")

    original = img_array_mus.reshape(-1)[:16]
    resultat = result_array.reshape(-1)[:16]

    print("Original:", original)
    print("Resultat:", resultat)
    print("Forskel:", resultat.astype(int) - original.astype(int))
    print("Udtrukket tekst:", hidden_message)
