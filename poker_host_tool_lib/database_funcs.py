import os
import dotenv
import libsql
import hashlib

# authenticate and connect to database
def authenticate():
    """Authentication function"""
    dotenv.load_dotenv()
    DATABASE_DIRECTORY = os.getenv("DATABASE_DIR")
    url = os.getenv("TURSO_DATABASE_URL")
    auth_token = os.getenv("TURSO_AUTH_TOKEN")
    conn = libsql.connect(os.getenv("DATABASE_DIR"), sync_url=url, auth_token=auth_token)
    conn.sync()
    return conn

def hash_string(text):
    """hashing function to keep things standard"""
    # hash password
    text_hash = hashlib.sha256()
    text_hash.update(text.encode())
    return text_hash.hexdigest()

def wake_database():
    """Sends a quick command to wake database for faster operations"""
    conn = authenticate()
    try:
        conn.execute("SELECT * FROM YourTableName WHERE 1 = 0").fetchall()
    except Exception as e:
        print(f"An error as occured: {e}")
        return -1
    return 0

def create_player(name, username, password, card_UID=None):
    """Creates a player and stores it in the data base

    Args:
        name: player name
        username: players username, must be unique
        password: plain text password, will be hashed before storing to db
        card_UID: rfid card uid, optional
    
    Returns:
        0: task successfull
        1: unknown error
        2: username already exists
    """
    password = hash_string(password)

    conn = authenticate()

    query = """
        INSERT INTO Players (name, username, password)
        VALUES (?, ?, ?);
    """

    try:
        conn.execute(query, (name, username, password))
        conn.commit()
    except Exception as e:
        if "UNIQUE constraint failed: Players.username" in str(e):
            print(f"Error: username: '{username}' already exists!")
            return 2
        else:
            print(f"An unknown error has occured: {str(e)}")
            return 1
    return 0

def authenticate_player_password(username, password):
    """Checks database to authenticate player, returns true or false"""
    password = hash_string(password)
    res = False

    conn = authenticate()

    query = """
        SELECT 1 FROM Players WHERE username = ? AND password = ?;
    """

    try:
        res = conn.execute(query, (username, password)).fetchone()
        res = False if res is None else True
    except Exception as e:
        print(f"An unknown error has occured: {e}")
    
    return res

def authenticate_player_rfid(card_uid):
    pass