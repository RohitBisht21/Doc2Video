"""Salesforce I/O for the render pipeline (no external deps, urllib only).

Auth: OAuth2 client-credentials flow on a Connected App.
Env vars required: SF_INSTANCE_URL, SF_CLIENT_ID, SF_CLIENT_SECRET

Commands:
  python3 pipeline/sf_io.py download --content-version-id 068xx... --out input
      Downloads the document; prints the saved file path on the last line.

  python3 pipeline/sf_io.py upload --file video/out/walkthrough.mp4 \
      --title "Product Walkthrough" [--record-id 001xx...]
      Uploads the MP4 as a ContentVersion (linked to record if given);
      prints the new ContentVersion Id on the last line.
"""
import argparse
import json
import mimetypes
import os
import sys
import urllib.parse
import urllib.request
import uuid

API = "v61.0"


def env(name):
    v = os.environ.get(name)
    if not v:
        sys.exit(f"Missing env var {name}")
    return v.rstrip("/")


def get_token():
    instance = env("SF_INSTANCE_URL")
    data = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": env("SF_CLIENT_ID"),
        "client_secret": env("SF_CLIENT_SECRET"),
    }).encode()
    req = urllib.request.Request(f"{instance}/services/oauth2/token", data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        tok = json.load(r)
    return tok["instance_url"].rstrip("/"), tok["access_token"]


def sf_get(instance, token, path, raw=False):
    req = urllib.request.Request(
        f"{instance}{path}", headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read() if raw else json.load(r)


def download(cvid, out_base):
    instance, token = get_token()
    meta = sf_get(instance, token,
                  f"/services/data/{API}/sobjects/ContentVersion/{cvid}"
                  "?fields=Title,FileExtension")
    ext = (meta.get("FileExtension") or "docx").lower()
    blob = sf_get(instance, token,
                  f"/services/data/{API}/sobjects/ContentVersion/{cvid}"
                  "/VersionData", raw=True)
    path = f"{out_base}.{ext}"
    with open(path, "wb") as f:
        f.write(blob)
    print(f"Downloaded {meta.get('Title')} ({len(blob)} bytes)")
    print(path)
    return path


def upload(file_path, title, record_id=None):
    instance, token = get_token()
    boundary = uuid.uuid4().hex
    entity = {"Title": title, "PathOnClient": os.path.basename(file_path)}
    if record_id:
        entity["FirstPublishLocationId"] = record_id
    with open(file_path, "rb") as f:
        blob = f.read()
    ctype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="entity_content"\r\n',
        b"Content-Type: application/json\r\n\r\n",
        json.dumps(entity).encode(), b"\r\n",
        f"--{boundary}\r\n".encode(),
        ("Content-Disposition: form-data; name=\"VersionData\"; "
         f"filename=\"{os.path.basename(file_path)}\"\r\n").encode(),
        f"Content-Type: {ctype}\r\n\r\n".encode(),
        blob, b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    req = urllib.request.Request(
        f"{instance}/services/data/{API}/sobjects/ContentVersion",
        data=body,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        })
    with urllib.request.urlopen(req, timeout=300) as r:
        res = json.load(r)
    print(f"Uploaded video as ContentVersion ({len(blob)} bytes)")
    print(res["id"])
    return res["id"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("download")
    d.add_argument("--content-version-id", required=True)
    d.add_argument("--out", default="input_doc")
    u = sub.add_parser("upload")
    u.add_argument("--file", required=True)
    u.add_argument("--title", default="Product Walkthrough")
    u.add_argument("--record-id", default=None)
    a = ap.parse_args()
    if a.cmd == "download":
        download(a.content_version_id, a.out)
    else:
        upload(a.file, a.title, a.record_id)
