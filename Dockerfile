# Small official Python image
FROM python:3.12-slim

# All following commands run inside /app
WORKDIR /app

# Show output immediately instead of buffering it
ENV PYTHONUNBUFFERED=1

# Install dependencies first: Docker reuses this step when only the code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the script and the default list of sites
COPY check.py sites.txt ./

# ENTRYPOINT lets you add flags, e.g. docker run uptimewatch --json
ENTRYPOINT ["python", "check.py"]
