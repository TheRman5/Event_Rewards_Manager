from fastapi import FastAPI
app = FastAPI(title='Event Tracking API')
@app.get('/health')
def health():
    return {'status': 'healthy'}
