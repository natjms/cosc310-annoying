# cosc310-annoying - Final M3 Submission

Food Delivery application with a Svelte front end and a FastAPI-based backend
that uses .json for data persistence.

## Team Name

Our team name is 'Annoying Team'.

## Running the application with Docker

NOTE: these instructions assume you are running them from the **project root**.
Some of these files have also been provided in `docs/milestone3` as required for
the submission, however you must run and (if required, build) the containers from
the project root.

This application is dockerized! Everything you need to run the front end and
backend is defined in the `compose.yml`. Run:

```
docker compose up

# To build the containers:
docker compose up --build
```

- Back end base URL: <http://localhost:8000/>
- Back end Swagger docs: <http://localhost:8000/docs>
- Front end: <http://localhost:8001>

Note that the front end is accessible at a different port than you would have
automatically assigned when running the application locally. With docker, it'll
always be 8000 and 8001

There are three users in the representative data. Here are their credentials:
- username: "admin", password: "password" - The admin/platform owner. Can manage all restaurants
- username: "owner", password: "password" - The restaurateur. Can manage their own restaurants and handle deliveries
- username: "customer", password: "password" - The customer. Can add to their cart and place orders

## Required Python version

The Python version needs to be >= 3.13.5

## Manual setup instructions

If you're using Linux, make sure you have the Python Headers installed (package
name is `python-dev` on Debian, Ubuntu and so on)

### Virtual-environment instructions
For Windows:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
```

For \*Nix/Mac:

```
python -m venv .venv && source .venv/bin/activate
```

### Dependency installation
With the venv activated: `pip install -r requirements.txt`

### Configuration
This project uses a .env (dotenv) file for configuration. An example `.env`
file is provided at `example.env` which defines the default, suggested
configuration. Before running the application you must copy this file to `.env`
at the repository root and edit it accordingly. `.env` is used to configure both
the backend and front end. On \*Nix:

```bash
cp example.env .env
cp web/example.env web/.env
```

To make development easier, the backend prints what data directory was passed
(through the env) to it on startup, and `.env.dev` can be created to set the
location of an alternative data directory, similar to `example.env` above.

By default, the backend will load `repo-root/.env` and the front end will load
`repo-root/web/.env`. Make sure you have these files! In the docker containers,
these dotenv files are actually a part of the built image so you don't have to
worry about it.

Note: The application provides a way in the form of a file called
`regen-data.py`. This file generates initial representative data. Any
contributors are expected to keep track of their changes, if any, to the
representative data.

### Local development

#### Backend

From the project root, run `python -m fastapi dev`

Visit <http://localhost:8000/docs> to access the docs and verify that it's
running

#### Front end

This is provided as a Vite application. You can start the application like so:

```
cd web
npm install
npm run dev
```

By default, the frontend will be available at <http://localhost:5173/>

## API endpoint paths (top-level; see design/ for further details)

```bash
/docs
/api/
/api/health
```

## /docs path

It is exposed by default. The path is <127.0.0.1:8000/docs>

## Representative data

Assuming '/' is the project root directory: `/data/`. `regen-data.py` can be
used to restore this if necessary, however the folder and a .env file pointing
to it must exist beforehand, and everything except the users will be appended
so it is possible to end up with duplicate copies.

## Testing with Pytest
run: `python -m pytest --doctest-modules` from the project root with the virtual
environment activated

## Repository structure

We decided to not deviate much from the conventional root structure for layered
FastAPI projects. A top level overview of the project root is present below:

```bash
root/app <- contains the backend (api, repositories, schemas/models, services)
root/tests <- houses the tests along with their data
root/web <- the web-based frontend application
root/scrum <- has team agreement, scrum and other project planning related data
```
