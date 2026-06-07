FROM python:3.13.7

WORKDIR /atlas-code

COPY ./atlas-shared-app /atlas-code/atlas-shared-app

COPY ./atlas-app-billing/requirements.txt /atlas-code/requirements.txt

RUN sed -i 's|/Users/dev/Workspaces/atlas/atlas-shared-app|/atlas-code/atlas-shared-app|g' /atlas-code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /atlas-code/requirements.txt

COPY ./atlas-app-billing/app /atlas-code/app
COPY ./atlas-app-billing/.docker.env /atlas-code/.env

COPY ./atlas-app-billing/startup.sh /atlas-code/startup.sh
RUN chmod +x /atlas-code/startup.sh

CMD ["/atlas-code/startup.sh"]
