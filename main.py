import requests
import json
import pandas as pd
import time

BASE_URL = "https://www.cnj.jus.br/corregedoria/seguranca/serventias_extrajudiciais/"
HOME_URL = "https://www.cnj.jus.br/onde-fazer-apostilamento/"

UFS = [
    "AC","AL","AP","AM","BA","CE","DF","ES","GO","MA","MT",
    "MS","MG","PA","PB","PR","PE","PI","RJ","RN","RS",
    "RO","RR","SC","SP","SE","TO"
]

session = requests.Session()

session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": HOME_URL
})

# 🔹 MUITO IMPORTANTE: gerar sessão
session.get(HOME_URL)

resultado = []


def safe_json(response):
    try:
        return response.json()
    except:
        print("⚠️ Resposta inválida:")
        print(response.status_code)
        print(response.text[:300])
        return None


def buscar_cidades(uf):
    params = {
        "d": "consulta_extra",
        "a": "consulta_extra",
        "f": "haiaCidades",
        "uf": uf
    }
    r = session.get(BASE_URL, params=params)
    return safe_json(r)


def buscar_cartorios(id_cidade):
    params = {
        "d": "consulta_extra",
        "a": "consulta_extra",
        "f": "haiaServentias",
        "idCidade": id_cidade
    }
    r = session.get(BASE_URL, params=params)
    return safe_json(r)


def buscar_detalhes(cns):
    params = {
        "d": "consulta_extra",
        "a": "consulta_extra",
        "f": "seiApostila",
        "cns": cns
    }
    r = session.get(BASE_URL, params=params)
    return safe_json(r)


for uf in UFS:
    print(f"🔎 Processando UF: {uf}")
    cidades = buscar_cidades(uf)

    if not cidades:
        continue

    for cidade in cidades:
        print(f"   → Cidade: {cidade['cidade']}")
        cartorios = buscar_cartorios(cidade["id"])

        if not cartorios:
            continue

        for cartorio in cartorios:
            cns = cartorio["cns"]
            detalhes = buscar_detalhes(cns)

            if detalhes:
                resultado.append({
                    "UF": uf,
                    "Cidade": cidade["cidade"],
                    "Nome": detalhes.get("DSC_DENOMINACAO_SERVENTIA"),
                    "Telefone": detalhes.get("num_telefone_serventia"),
                    "Telefone2": detalhes.get("num_telefone_serventia_2"),
                    "Email": detalhes.get("DSC_EMAIL_SERVENTIA"),
                    "Responsavel": detalhes.get("responsavel")
                })

            time.sleep(0.4)

df = pd.DataFrame(resultado)
df.to_csv("cartorios_apostila.csv", index=False, encoding="utf-8-sig")

print("✅ Finalizado!")
