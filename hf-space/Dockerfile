FROM python:3.13-slim
ENV HOME=/home/user PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN useradd -m -u 1000 user && mkdir /home/user/app && chown user:user /home/user/app
WORKDIR /home/user/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=user:user . .
USER user
RUN python -m zipfile -e samples.zip . && python -c "import engine, survey_tools, crop_panel, train_crops"
EXPOSE 7860
CMD ["streamlit","run","app.py","--server.address=0.0.0.0","--server.port=7860","--server.headless=true","--server.maxUploadSize=80","--browser.gatherUsageStats=false","--server.fileWatcherType=none"]
