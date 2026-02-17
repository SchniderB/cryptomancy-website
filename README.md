# Cryptomancy Website

The companion website for [Cryptomancy](https://github.com/SchniderB/Cryptomancy), a centralized cryptocurrency dashboard. Built with Flask and Bootstrap, the website presents the project, provides app downloads and tutorials, and includes legal pages (terms of use, privacy policy).

Centralize your wallets, customize your dashboard of assets, automate your trading strategy and share your favorite ideas with the community.

<p align="center">
  <img src="docs/screenshot_home.png" alt="Home page" width="700">
</p>

<p align="center">
  <img src="docs/screenshot_tutorial.png" alt="About Us page" width="700">
</p>

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation & Setup](#installation--setup)
3. [Project Timeline](#project-timeline)
4. [License & Copyright](#license--copyright)

---

## Prerequisites

- [Docker](https://docs.docker.com/engine/install/) and [Docker Compose](https://docs.docker.com/compose/install/)
- A `.env` file at the project root with the following variables:
  ```
  MONGO_USERNAME=<your_mongo_username>
  MONGO_PASSWORD=<your_mongo_password>
  MONGO_DATA_PATH=<path_to_mongo_data_volume>  # optional, defaults to a Docker volume
  ```

---

## Installation & Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/SchniderB/cryptomancy-website.git
   cd cryptomancy-website
   ```

2. Create your `.env` file (see [Prerequisites](#prerequisites)).

3. Build and start all services (Flask app, MongoDB, API):
   ```bash
   docker compose up -d
   ```

4. The website is accessible at `http://localhost:8090`.

To rebuild after code changes:
```bash
docker compose build && docker compose down && docker compose up -d
```

For detailed developer instructions (maintenance mode, update procedures, file structure), see [docs/DEVELOPER.md](docs/DEVELOPER.md).

---

## Project Timeline

- **Start date:** March 2023
- **Completion date:** August 2023
- **Maintenance status:** Inactive

---

## License & Copyright

### Disclaimer

This project is provided for educational and development purposes only. The creators assume no liability for financial loss, data loss, or system issues arising from use. This application does not constitute financial advice.

### Usage Terms

The application and source code cannot be utilized for commercial purposes or as a foundation for commercial ventures without explicit written authorization from the authors.

### Authors

- **Boris Schnider:** Developer
- **Arnaud Vanolli:** Developer

---

*&copy; 2023 Cryptomancy. All rights reserved.*
