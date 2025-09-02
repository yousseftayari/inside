# Inside Project

## Description
The **Inside** project is an enterprise solution that allows the management of scanned electronic labels with barcode codes, creating and modifying electronic cards, managing their states, and includes login and registration pages.

The project consists of two main parts:
1. **Backend** (Python - Flask)
2. **Frontend** (Angular)

### Features
- Scanning and managing electronic labels (with barcode)
- Create and modify electronic cards
- Manage the states of electronic cards
- User authentication (login and register pages)

## Prerequisites

Before running the project, ensure that you have the following installed:

### Backend (Python)
- Python version: **3.8** or higher (Recommended: LTS version)
  - Install Python from the official website: [Python 3.8 LTS](https://www.python.org/downloads/release/python-380/)
  
- Flask: Python web framework used for the backend.
  - To install Flask, run the following:
    ```bash
    pip install Flask
    ```

### Frontend (Angular)
- Node.js: Version **LTS** (Angular 19 requires Node.js 16.x.x or later)
  - Install Node.js from the official website: [Node.js LTS](https://nodejs.org/en/)
  
- Angular CLI: To manage the Angular frontend.
  - Install Angular CLI globally using the following command:
    ```bash
    npm install -g @angular/cli
    ```

### Additional Requirements
- Wi-Fi-connected devices (to run the project on multiple devices across the network).

## Project Setup

### Backend (Python)
1. Navigate to the `backend` directory of the project.
2. Run the Python backend with the following command:
    ```bash
    python app.py
    ```
3. This will start the backend server, and you can access it locally through `http://localhost:5000`.

### Frontend (Angular)
1. Navigate to the `frontend` directory.
2. Install the required dependencies using npm:
    ```bash
    npm install
    ```
3. Run the Angular app:
    ```bash
    ng serve --host 0.0.0.0 --open
    ```
    - `--host 0.0.0.0`: Makes the app accessible on your local network (to devices connected to the same Wi-Fi).
    - `--open`: Automatically opens the app in your default web browser.

### Running the Project on Wi-Fi Devices
- Make sure both the backend and frontend servers are running.
- Ensure your devices are connected to the same Wi-Fi network.
- You can access the frontend on other devices using the IP address of your host machine (e.g., `http://<host-ip>:4200`).

### Logging In / Registering
1. Navigate to the login or registration page through the frontend.
2. Create an account or log in with your existing credentials.

## Development Setup

1. Clone the repository:
    ```bash
    git clone https://github.com/yousseftayari/inside.git
    cd inside
    ```

2. Backend Setup:
    - Navigate to the `backend` directory and set up the virtual environment (optional but recommended):
      ```bash
      python -m venv venv
      source venv/bin/activate  # On Windows, use venv\Scripts\activate
      ```
    - Install dependencies:
      ```bash
      pip install -r requirements.txt
      ```

3. Frontend Setup:
    - Navigate to the `frontend` directory and install the required npm packages:
      ```bash
      npm install
      ```

4. Start the project:
    - Backend: `python app.py`
    - Frontend: `ng serve --host 0.0.0.0 --open`

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing
Feel free to fork the repository, create issues, and submit pull requests. Contributions are welcome!

