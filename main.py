from urllib.parse import urlparse, parse_qs
import textwrap
import json

import requests
import yt_dlp

import os
from openai import OpenAI

def get_transcript_text(youtube_url: str) -> str:
    """
    Récupère la transcription (sous-titres) d'une vidéo YouTube en utilisant yt-dlp.
    On essaie d'abord les sous-titres FR puis EN, automatiques ou non.
    """
    ydl_opts = {
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitlesformat": "json3",     # format structuré, plus simple à parser
        "subtitleslangs": ["fr", "en"], # on demande FR puis EN
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(youtube_url, download=False)

    # Sous-titres "normaux" puis automatiques
    subtitles = info.get("subtitles") or {}
    auto_subtitles = info.get("automatic_captions") or {}

    # On essaie dans cet ordre : FR normale, EN normale, FR auto, EN auto
    candidate_sources = [
        subtitles,
        auto_subtitles,
    ]
    candidate_langs = ["fr", "en"]

    subtitle_url = None

    for sources in candidate_sources:
        for lang in candidate_langs:
            if lang in sources and sources[lang]:
                # On prend la première version dispo
                subtitle_url = sources[lang][0]["url"]
                break
        if subtitle_url:
            break

    if not subtitle_url:
        raise RuntimeError("Aucune transcription (sous-titres) FR ou EN trouvée pour cette vidéo.")

    # On télécharge le fichier de sous-titres (format json3 normalement)
    resp = requests.get(subtitle_url)
    if resp.status_code != 200:
        raise RuntimeError(f"Impossible de télécharger les sous-titres (code HTTP {resp.status_code}).")

    data = resp.text

    # On essaie de parser en JSON (format json3)
    try:
        j = json.loads(data)
        texts = []
        for ev in j.get("events", []):
            segs = ev.get("segs", [])
            if not segs:
                continue
            for seg in segs:
                t = seg.get("utf8", "")
                t = t.replace("\n", " ").strip()
                if t:
                    texts.append(t)
        if not texts:
            raise RuntimeError("Le fichier de sous-titres est vide ou illisible.")
        return " ".join(texts)

    except json.JSONDecodeError:
        # Si ce n'est pas du JSON (par exemple VTT/SRT), on filtre grossièrement les lignes
        lines = []
        for line in data.splitlines():
            s = line.strip()
            # On vire les indices numériques et les timecodes (-->)
            if not s or s.isdigit() or "-->" in s:
                continue
            lines.append(s)
        if not lines:
            raise RuntimeError("Impossible d'extraire du texte des sous-titres.")
        return " ".join(lines)

def summarize_text(text: str, language: str = "fr") -> str:
    """
    Résume le texte avec un modèle d'IA via l'API OpenAI.
    `language` peut être "fr" ou "en" pour la langue du résumé.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("La variable d'environnement OPENAI_API_KEY n'est pas définie.")

    client = OpenAI(api_key=api_key)

    # On tronque un peu si la vidéo est TRÈS longue (pour éviter d'envoyer 1h de texte d'un coup)
    if len(text) > 15000:
        text = text[:15000]

    prompt = f"""
Tu es un assistant qui résume des vidéos YouTube.
Voici la transcription de la vidéo. Donne un résumé clair et structuré en {language}.

Texte à résumer :
{text}
"""

    response = client.responses.create(
        model="gpt-4.1-mini", 
        input=prompt,
    )

    # Récupérer le texte généré
    output = response.output[0].content[0].text
    return output


def main():
    youtube_url = input("Entre le lien de la vidéo YouTube : ").strip()
    print(f"\nLien détecté : {youtube_url}")

    try:
        transcript_text = get_transcript_text(youtube_url)
    except RuntimeError as e:
        print("\n❌", e)
        return
    except Exception as e:
        print("\n❌ Erreur inattendue :", e)
        return

    print("\n✅ Transcription récupérée !")
    print("\n--- Aperçu du début de la transcription ---\n")
    preview = textwrap.shorten(transcript_text, width=500, placeholder=" ...")
    print(preview)

   
    print("\n🧠 Génération du résumé avec l'IA...\n")
    try:
        summary = summarize_text(transcript_text, language="fr")
    except RuntimeError as e:
        print("\n❌ Erreur IA :", e)
        return
    except Exception as e:
        print("\n❌ Erreur inattendue côté IA :", e)
        return

    print("\n--- Résumé de la vidéo ---\n")
    print(summary)


if __name__ == "__main__":
    main()
