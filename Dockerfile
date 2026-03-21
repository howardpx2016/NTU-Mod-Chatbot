# Base image
FROM python:3.11.9

# Set up and copy into work directory
WORKDIR /usr/src/app
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy sitecustomize.py for sqlite configuration
COPY sitecustomize.py /usr/local/lib/python3.11/site-packages/

# define the port number the container should expose
EXPOSE 8501

# run the command
CMD ["streamlit", "run", "./src/app.py", "--server.address=0.0.0.0"]