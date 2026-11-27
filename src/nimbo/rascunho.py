import re
import unicodedata


def slugify(text):
    text = text.lower()
    text = unicodedata.normalize("NFKD", text)
    print(text)

    text = text.encode("ascii", "ignore").decode("utf-8")
    print(text)

    text = re.sub(r"[^a-z0-9]+", "-", text)
    print(text)

    return text.strip("-")


resultado = slugify("Plano Pró: preços & SLA")
print(resultado)
print(resultado == "plano-pro-precos-sla")