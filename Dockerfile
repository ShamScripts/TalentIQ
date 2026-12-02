# TalentIQ Streamlit app container (starter). Build: docker build -t talentiq .  Run: docker run -p 8501:8501 talentiq
FROM python:3.13-slim
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
# The repository ships the Gold warehouse, SQL outputs and model artifacts; rebuild with `python run_all.py` if needed.
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')" || exit 1
CMD ["streamlit", "run", "app/TalentIQ.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
