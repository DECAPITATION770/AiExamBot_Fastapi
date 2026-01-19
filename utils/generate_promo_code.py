import random

def generate_promocode(
        length: int = 6,
        choices: str = "QWERTYUIOPASDFGHJKLZXCVBNM0987654321"
):
    return "".join(random.choices(choices, k=length))