from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(port=5000)  # users service runs on port 5000