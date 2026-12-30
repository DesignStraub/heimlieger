"""Short ueber die YouTube Data API hochladen. Texte kommen aus docs/YouTube.md.
uv run --with google-api-python-client --with google-auth python video/youtube.py <token.json> kanal
... <token.json> hoch video.mp4      laedt privat hoch, mit Untertiteln
... <token.json> frei <video-id>     stellt auf oeffentlich
... <token.json> stand <video-id>"""
import re, sys
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
W=Path(__file__).resolve().parent.parent
c=Credentials.from_authorized_user_file(sys.argv[1])
if not c.valid: c.refresh(Request())      # nur im Speicher, die Datei bleibt unveraendert
y=build("youtube","v3",credentials=c,cache_discovery=False); was=sys.argv[2]
def stand(i):
    v=y.videos().list(part="snippet,status,processingDetails,contentDetails",id=i).execute()["items"][0]
    print(v["snippet"]["channelTitle"],"|",v["snippet"]["title"],"|",v["status"]["privacyStatus"],v["status"]["uploadStatus"],v["status"].get("rejectionReason",""),"|",v["contentDetails"].get("duration"),"|",v.get("processingDetails",{}).get("processingStatus"))
    return v
if was=="kanal":
    for k in y.channels().list(part="snippet,contentDetails",mine=True).execute()["items"]:
        print(k["snippet"]["title"],k["snippet"].get("customUrl"))
        for v in y.playlistItems().list(part="snippet,status",playlistId=k["contentDetails"]["relatedPlaylists"]["uploads"],maxResults=8).execute()["items"]:
            print(" ",v["snippet"]["publishedAt"][:10],v["status"]["privacyStatus"],v["snippet"]["resourceId"]["videoId"],v["snippet"]["title"])
elif was=="hoch":
    t=(W/"docs/YouTube.md").read_text(); teil=lambda n: re.search(rf"^## {n}\n+(.*?)(?=\n## |\Z)",t,re.S|re.M)[1].strip()
    r=y.videos().insert(part="snippet,status",body={"snippet":{"title":teil("Titel"),"description":teil("Beschreibung"),"categoryId":"23","defaultLanguage":"de","defaultAudioLanguage":"de","tags":["Blender","Fusion 360","KI","Comedy","Konzept"]},
        "status":{"privacyStatus":"private","selfDeclaredMadeForKids":False}},media_body=MediaFileUpload(sys.argv[3],mimetype="video/mp4",chunksize=16<<20,resumable=True))
    a=None
    while a is None: _,a=r.next_chunk()
    print("ID",a["id"],flush=True)
    y.captions().insert(part="snippet",body={"snippet":{"videoId":a["id"],"language":"de","name":"Deutsch","isDraft":False}},media_body=MediaFileUpload(str(W/"video/untertitel.srt"),mimetype="application/octet-stream")).execute()
    stand(a["id"])
elif was=="frei":
    s=stand(sys.argv[3])["status"]
    y.videos().update(part="status",body={"id":sys.argv[3],"status":{"privacyStatus":"public","selfDeclaredMadeForKids":False,"license":s["license"],"embeddable":s["embeddable"],"publicStatsViewable":s["publicStatsViewable"]}}).execute(); stand(sys.argv[3])
else: stand(sys.argv[3])
