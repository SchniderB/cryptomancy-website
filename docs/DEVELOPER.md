# Cryptomancy Website #

This README contains all the documentation required to understand the structure and deployment 
of the website.

### Install Docker on the server
Follow the steps described on the [Docker website part 1](https://docs.docker.com/engine/install/ubuntu/) for the installation, 
and on the [Docker website part 2](https://docs.docker.com/engine/install/linux-postinstall/) to set up the permissions.

### Deploy website
The whole website can be deployed with a single command once Docker has been installed 
on the server:
```bash
docker compose up -d
```

### Update website

#### Warning message
One day before the update of the website, print a warning message on the website that will inform the user of the update 
date and time:
```bash
find . -name "*header.html" | while read header_file; do sed -i 's/style="display: none" id="maintenance-auto-activate-div"/style="" id="maintenance-auto-activate-div"/' $header_file; sed -i -e 's/id="maintenance-auto-activate-div" class="maintenanceMsg">.*<\/div>/id="maintenance-auto-activate-div" class="maintenanceMsg">Cryptomancy will be down on Friday, 12 May 2023, from 01:00:00 to 10:00:00 AM CEST. <\/div>/' $header_file; done
```
The layout of four different pages should also be temporarily adjusted by preventing the transparency of the header, by commenting out 
the transparency Javascript code at the end of `index.html` and at the beginning of `contact.html`, `login.html` and `signup.html`.

On the update date, remove the warning message:
```bash
find . -name "*header.html" | while read header_file; do sed -i 's/style="" id="maintenance-auto-activate-div"/style="display: none" id="maintenance-auto-activate-div"/' $header_file; done
```
The code for the transparency of the header should be uncommented in the files `index.html`, `contact.html`, `login.html` and `signup.html`.

#### Maintenance page
In case the update requires some time, the maintenance page can be activated to redirect any website accession to this latter 
page. The value of the `MAINTENANCE_MODE` variable must be set to `True` on the following line of the file `__init__.py` to 
activate the redirection:
```python
from flask import Flask

app = Flask(__name__)
app.config['MAINTENANCE_MODE'] = True  # THIS LINE MUST BE MODIFIED
from app import routes
```
The value must be set to `False` again to stop the redirection and should therefore remain as the default value.

#### Apply the code changes
```bash
git pull
```

#### Render the changes
Following a code modification, the developer will need to run the following commands 
for the changes to be applied and rendered:
```bash
docker compose build
docker compose down
docker compose up -d
```

### File location

#### Docker files and config files
- `Dockerfile`: Installs the image of the Docker base system, the dependencies and sets the 
permissions
- `docker-compose.yml`: Sets the basic behavior of the container, the command to deploy the 
website and the port mapping
- `run_prod.py`: Python script which is executed by the docker system to deploy the whole 
Flask website by calling the file `__init__.py` which will deploy the different routes defined 
in the file `routes.py`
- `requirements.txt`: Python dependency list which is used for the deployment of the Docker 
container
- `routes.py`: Script that defines the different routes of the website and links each route to 
the corresponding HTML page

#### HTML templates
The HTML templates for each page of the website are stored in the folder `app/templates/`

#### Styling files
The styling files of the website are CSS files stored in the folder `app/static/css/`

#### Download folder
The folder `app/static/download/` contains all the downloadable files of the website

#### Image folder
The folder `app/static/img/` contains all the image files of the website
