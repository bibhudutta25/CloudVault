import os
import re
import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

load_dotenv()

def create_app(s3=None, bucket=None):
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
    bucket = bucket or os.getenv('S3_BUCKET_NAME')
    if not bucket:
        raise RuntimeError('Set S3_BUCKET_NAME in .env first')
    if s3 is None:
        s3 = boto3.client('s3', region_name=os.getenv('AWS_DEFAULT_REGION', 'ap-south-1'), config=Config(signature_version='s3v4'))

    def valid(name):
        return bool(re.fullmatch(r'[A-Za-z0-9_-]{1,50}', name))

    def listing(name):
        if not name:
            return []
        return [o['Key'] for p in s3.get_paginator('list_objects_v2').paginate(Bucket=bucket, Prefix=name+'/') for o in p.get('Contents', []) if not o['Key'].endswith('/')]

    @app.get('/')
    def home():
        name = request.args.get('username', '').strip()
        if name and not valid(name):
            return 'Invalid username', 400
        return render_template('index.html', username=name, files=listing(name))

    @app.post('/upload')
    def upload():
        name = request.form.get('username', '').strip()
        files = request.files.getlist('files')
        names = [secure_filename(f.filename or '') for f in files]
        if not valid(name) or not 1 <= len(files) <= 5 or not all(names) or len(set(names)) != len(names):
            return 'Enter a valid username and select 1–5 files with distinct valid names.', 400
        for f, filename in zip(files, names):
            s3.upload_fileobj(f, bucket, name+'/'+filename)
        return redirect(url_for('home', username=name))

    @app.post('/generate-url')
    def generate():
        name = request.form.get('username', '').strip()
        key = request.form.get('key', '')
        try:
            seconds = int(request.form.get('duration', '900'))
        except ValueError:
            return 'Invalid duration', 400
        if not valid(name) or not 60 <= seconds <= 86400:
            return 'Invalid username or duration', 400
        files = listing(name)
        if key not in files:
            return 'File not found', 404
        link = s3.generate_presigned_url('get_object', Params={'Bucket':bucket,'Key':key,'ResponseContentDisposition':'attachment'}, ExpiresIn=seconds)
        return render_template('index.html', username=name, files=files, link=link, duration=seconds)

    @app.errorhandler(ClientError)
    @app.errorhandler(BotoCoreError)
    def aws_error(error):
        app.logger.error('AWS request failed: %s', type(error).__name__)
        return 'AWS request failed. Check bucket, region, credentials and IAM permissions.', 502

    return app

if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=5000)
