import os
os.environ.setdefault('DEMO_MODE','true')
os.environ.setdefault('DATABASE_URL','sqlite:///:memory:')
from app import extraction
import httpx

def test_gemini_request_and_parse(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY','test-only')
    monkeypatch.setenv('GEMINI_MODEL','test-model')
    def fake(url,headers,json,timeout):
        assert url.endswith('test-model:generateContent')
        assert headers['x-goog-api-key']=='test-only'
        assert json['contents'][0]['parts'][1]['inlineData']['mimeType']=='image/jpeg'
        assert json['generationConfig']['responseMimeType']=='application/json'
        return httpx.Response(200,json={'candidates':[{'content':{'parts':[{'text':'{"vocabularies":[{"word":"test","meaning_vi":"kiểm tra","needs_review":false}]}'}]}}]})
    monkeypatch.setattr(extraction.httpx,'post',fake)
    assert extraction.extract(b'image')[0]['word']=='test'
