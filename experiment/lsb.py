import numpy as np

#Python Imaging Library (PIL) bruges til at arbejde med billeder.
from PIL import Image


#Hjælpefunktioner
def text_to_bits(text):
    #lav tekst om til et array af bits
    text_in_bytes = text.encode("utf-8")
    text_byte_array = np.frombuffer(text_in_bytes, dtype=np.uint8)
    return np.unpackbits(text_byte_array)

def bits_to_text(bits):
    #lav et array af bits om til tekst
    text_byte_array = np.packbits(bits)
    text_in_bytes = text_byte_array.tobytes()
    return text_in_bytes.decode("utf-8")


def rgb_img_to_array(img):
    #convertere billed til array, kun med RGB
    img = img.convert("RGB")
    return np.array(img)

def embed_bits(img, text):
    #embedder bits fra text i billedets LSB
    flat_img_array = rgb_img_to_array(img).reshape(-1)
    text_bits = text_to_bits(text)
    n = len(text_bits)
    valgte_pixels = flat_img_array[:n]


    # Bitvis OG operator bruges til at rydde LSB i valgte pixels.
    # Eksempel:
      #10011011   (Pixelværdi: 155)
      #11111110   (Masken 0xFE: 254)
      #----------
      # 10011010   (Resultat: 154 -> gemmes i ryddet_lsb_pixels)
      # Det vil sige at den tvinger den sidste bit til 0, hvilket gør det muligt at gemme vores tekstbit i LSB.

    ryddet_lsb_pixels = valgte_pixels & 0xFE
    nyt = ryddet_lsb_pixels | text_bits
    flat_img_array[:n] = nyt
    return flat_img_array.reshape(rgb_img_to_array(img).shape)

def save_embedded_img(new_img):
    result = Image.fromarray(new_img)
    result.save("result.png")
    return 1
#Tjekker om billedet er stort nok til at indeholde teksten.
def check_input_against_img(img, text):
    text_bit_length = len(text_to_bits(text))
    img_bit_length = rgb_img_to_array(img).size
    if(text_bit_length > img_bit_length):
        print("image too small for input text")
        raise ValueError("image too small for input text")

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


def capacity_bits(image: np.ndarray) -> int:
    return int(np.asarray(image).size - HEADER_BITS)


def embed_bytes(data: bytes, image: np.ndarray) -> np.ndarray:
    img = np.asarray(image, dtype=np.uint8)

    # Header = hvor lang beskeden er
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
    text = input("skriv hemmlig besked: ")
    
    img = Image.open("mus.png")
    img_array = rgb_img_to_array(img)

    print("Billedets form:", img_array.shape)
    print("Tekst som bits:", text_to_bits(text))

    # Beskeden skal bruge 32 bits til headeren
    # plus 8 bits for hver byte i teksten
    needed_bits = HEADER_BITS + len(text.encode("utf-8")) * 8

    if needed_bits > img_array.size:
        raise ValueError("Image too small for input text")

    # Vigtigt: Brug den nye funktion med header
    new_img = embed_bytes(text.encode("utf-8"), img_array)
    save_embedded_img(new_img)

    # Åbn det færdige stego-billede og læs beskeden ud igen
    result_array = rgb_img_to_array(Image.open("result.png"))
    hidden_message = extract_bytes(result_array).decode("utf-8")

    original = img_array.reshape(-1)[:16]
    resultat = result_array.reshape(-1)[:16]

    print("Original:", original)
    print("Resultat:", resultat)
    print("Forskel:  ", resultat.astype(int) - original.astype(int))
    print("Udtrukket tekst:", hidden_message)
