import os
import json
import time
import urllib.request
import urllib.parse

TOKEN = os.environ.get("TELEGRAM_TOKEN")

if not TOKEN:
    raise RuntimeError("Falta configurar TELEGRAM_TOKEN")

API = f"https://api.telegram.org/bot{TOKEN}/"
ARQUIVO = "historico.json"

def carregar():
    try:
        with open(ARQUIVO, "r") as f:
            return json.load(f)
    except:
        return []

def guardar(dados):
    with open(ARQUIVO, "w") as f:
        json.dump(dados[-50:], f)

def enviar(chat, texto):
    dados = urllib.parse.urlencode({
        "chat_id": chat,
        "text": texto
    }).encode()
    urllib.request.urlopen(API + "sendMessage", data=dados)

def analisar():
    dados = carregar()
    if not dados:
        return "Ainda não existem resultados registados."

    r = dados.count("Vermelho")
    a = dados.count("Azul")
    e = dados.count("Empate")
    total = len(dados)

    return (
        f"📊 BAC BO AI\n\n"
        f"🔴 Vermelho: {r} ({r/total:.1%})\n"
        f"🔵 Azul: {a} ({a/total:.1%})\n"
        f"🟡 Empate: {e} ({e/total:.1%})\n\n"
        f"Total analisado: {total}\n"
        f"Estatísticas históricas, não previsões."
    )

def responder(chat, texto):
    if texto == "/start":
        enviar(chat, "🤖 BAC BO AI ATIVO!\n\n"
        "/sinais - Consultar análise\n"
        "/historico - Últimas rodadas\n"
        "/estatisticas - Ver estatísticas\n"
        "/analisar - Analisar resultados\n"
        "/registar vermelho\n"
        "/registar azul\n"
        "/registar empate")

    elif texto == "/sinais" or texto == "/analisar":
        enviar(chat, analisar())

    elif texto == "/estatisticas":
        enviar(chat, analisar())

    elif texto == "/historico":
        dados = carregar()
        enviar(chat, "📜 Histórico:\n" +
               ("\n".join(dados[-20:]) if dados else "Vazio"))

    elif texto.startswith("/registar "):
        resultado = texto.split(" ", 1)[1].strip().lower()
        opcoes = {
            "vermelho": "Vermelho",
            "azul": "Azul",
            "empate": "Empate"
        }
        if resultado not in opcoes:
            enviar(chat, "Usa vermelho, azul ou empate.")
            return

        dados = carregar()
        dados.append(opcoes[resultado])
        guardar(dados)
        enviar(chat, "✅ Resultado registado!")

def executar():
    offset = 0
    while True:
        try:
            url = API + f"getUpdates?offset={offset}&timeout=30"
            resposta = json.loads(
                urllib.request.urlopen(url, timeout=40).read()
            )
            for item in resposta.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message", {})
                if msg and msg.get("text"):
                    responder(
                        msg["chat"]["id"],
                        msg["text"].lower()
                    )
        except Exception as erro:
            print("Erro:", erro)
            time.sleep(5)

if __name__ == "__main__":
    executar()
