# 📚 Library Management System

A powerful and elegant Library Book Management System that offers a user-friendly web interface and efficient functionality. Utilizing the power of Python and Flask, it allows for seamless management of all library operations, increasing productivity and streamlining workflow.

## ✨ Features

- **Intuitive Web Interface:** Clean and modern design for easy navigation and usage.
- **Book Management:** Comprehensive tools to create, read, update, and delete book records.
- **Student & Patron Management:** Keep track of students/patrons, their contact details, and their borrowing status.
- **Issue & Return (Circulation):** Efficiently manage book borrowing and returning workflows.
- **Publisher Management:** Maintain a directory of publishers.
- **Librarian Management:** Role-based access control with login/logout functionalities.
- **Robust Error Handling:** Comprehensive exception handling and flash messages to provide immediate feedback to the user.
- **Data Persistence:** Local JSON storage or MongoDB integration to ensure your data is always safe.

  <img width="1024" height="559" alt="image" src="https://github.com/user-attachments/assets/62cfe7ce-9f11-470c-a11e-ed9fcef82b31" />
  <img width="1024" height="559" alt="image" src="https://github.com/user-attachments/assets/df0562e6-e4c6-4f12-9dc2-056b1292f94d" />
  <img width="1024" height="559" alt="image" src="https://github.com/user-attachments/assets/150b6576-b484-4a3d-90a0-d20b8fec3d25" />
  <img width="1024" height="559" alt="image" src="https://github.com/user-attachments/assets/6346a7e6-e4c3-4ec1-919c-2fee6bbb274f" />
  <img width="1024" height="559" alt="image" src="https://github.com/user-attachments/assets/6544a1a4-1304-4e92-a969-1ad1820db56d" />






## 🛠️ Technologies Used

- **Backend:** Python 3.8+, Flask, Colorama
- **Frontend:** HTML5, Vanilla CSS, Font Awesome (for icons)
- **Database:** Local JSON File / MongoDB (via PyMongo)

## 🚀 Getting Started

### Prerequisites

- Python 3.8+ installed

### Installation

1. Clone the repository and navigate into the project directory.
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

### Running the Application

To start the local web development server:

```bash
python app.py
```
*(Alternatively, you can run the CLI version using `python main_menu.py`)*

### Notes

- This version uses a local file `data.json` to persist data by default.
- If `colorama` is installed, the CLI menu will show colored output; otherwise, it falls back to plain text.
