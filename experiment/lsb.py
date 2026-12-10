import numpy as np

#Python Imaging Library (PIL) bruges til at arbejde med billeder.
from PIL import Image

#Konstanter
HEADER_BITS = 32


#Hjælpefunktioner: Bytes og Bits
    # Konverterer data fra bytes til 0'er og 1'er, så de kan gemmes i billedets LSB'er.
def bytes_to_bits(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, dtype=np.uint8)
    return np.unpackbits(arr)

    # Samler 0'er og 1'er tilbage til bytes, når den skjulte data læses ud af billedet.
def bits_to_bytes(bits: np.ndarray) -> bytes:
    return np.packbits(bits.astype(np.uint8)).tobytes()


#Hjælpefunktioner: Headers
    # Konverterer et tal til bits. Bruges her til at gemme beskedens længde i headeren.
def int_to_bits(value: int, n_bits: int) -> np.ndarray:
    return np.array([(value >> (n_bits - 1 - i)) & 1 for i in range(n_bits)], dtype=np.uint8)

def bits_to_int(bits: np.ndarray) -> int:
    #Konverterer headerens bits tilbage til et tal, så vi ved, hvor lang den skjulte besked er.
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value


#Kapacitet
    #Beregner hvor mange bits billedet kan bruge til den hemmelige data, efter headeren er trukket fra.
def capacity_bits(image: np.ndarray) -> int:
    return int(np.asarray(image).size - HEADER_BITS)




#LSB: Gemme Data
    #Gemmer data i billedets mindst betydende bits (LSB).
    #Først gemmes en 32-bit header med dataens længde, derefter gemmes selve dataen.
def embed_bytes(data: bytes, image: np.ndarray) -> np.ndarray:
    img = np.asarray(image, dtype=np.uint8)
    header_bits = int_to_bits(len(data), HEADER_BITS)
    bits = np.concatenate([header_bits, bytes_to_bits(data)])

    if bits.size > img.size:
        raise ValueError(
            f"Payload too large: needs {bits.size} bits but image holds {img.size}"
        )

    #Nulstiller hver valgt LSB og indsætter derefter den næste bit fra headeren eller payloaden
    flat = img.reshape(-1).copy()
    flat[: bits.size] = (flat[: bits.size] & 0xFE) | bits
    return flat.reshape(img.shape)


#LSB: Læse Data
    # Læser den skjulte data ud af billedets LSB'er.
    # Headeren læses først, så programmet ved præcis hvor mange bits der hører til beskeden.
def extract_bytes(image: np.ndarray) -> bytes:
    ## Henter kun den sidste bit fra hver farveværdi i billedet.
    img = np.asarray(image, dtype=np.uint8)
    lsb = img.reshape(-1) & 1

    if lsb.size < HEADER_BITS:
        raise ValueError("Image too small to contain a length header")

    length = bits_to_int(lsb[:HEADER_BITS])
    end = HEADER_BITS + length * 8

    if end > lsb.size:
        raise ValueError("Declared payload length exceeds available data")
    
    return bits_to_bytes(lsb[HEADER_BITS:end])