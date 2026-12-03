"""Private local or S3-backed media; storage names are server-generated."""
import os,re
from pathlib import Path
from . import store

def validate(name):
    if not re.fullmatch(r"[a-f0-9]{32}\.(png|mp4|mp3)",name or ""): raise ValueError("Invalid artifact name")
    return name

def s3():
    import boto3
    return boto3.client("s3",endpoint_url=os.getenv("S3_ENDPOINT") or None)

def publish(path):
    name=validate(path.name)
    if os.getenv("S3_BUCKET"):
        s3().upload_file(str(path),os.environ["S3_BUCKET"],"cineverse/"+name,ExtraArgs={"ServerSideEncryption":"AES256"})
    return name

def materialize(name,target):
    name=validate(name)
    if os.getenv("S3_BUCKET"):
        s3().download_file(os.environ["S3_BUCKET"],"cineverse/"+name,str(target))
    else:
        import shutil
        shutil.copyfile(store.ROOT/name,target)

def resolve_media(name):
    name=validate(name)
    if os.getenv("S3_BUCKET"):
        return s3().generate_presigned_url("get_object",Params={"Bucket":os.environ["S3_BUCKET"],"Key":"cineverse/"+name},ExpiresIn=120)
    return store.ROOT/name
