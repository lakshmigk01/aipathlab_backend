FROM python:3.11
# Copy function code
WORKDIR /code
COPY ./app /code/app
# Install the function's dependencies using file requirements.txt
# from your project folder.
COPY requirements.txt /code/requirements.txt
RUN pip3 install --no-cache-dir --upgrade -r requirements.txt 
# Set the CMD to your handler (could also be done as a parameter override outside of the Dockerfile)
CMD ["fastapi", "run", "app/api/ai_base.py", "--port", "8000"]