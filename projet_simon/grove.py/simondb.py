import sqlite3
import datetime

class UtilisateurDb:
    def __init__(self, database_name="simon.db"):
        self.connection = sqlite3.connect(database_name, check_same_thread=False)
        self.cursor = self.connection.cursor()
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS utilisateurs ("
            "userId INTEGER PRIMARY KEY AUTOINCREMENT, "
            "pseudo TEXT, score INTEGER, date TEXT, level INTEGER)"
        )
        self.connection.commit()

    def insert_valeurs(self, pseudo: str, score: int, level: int):
        date = datetime.datetime.now().isoformat()
        self.cursor.execute(
            "INSERT INTO utilisateurs (pseudo, score, date, level) VALUES (?, ?, ?, ?)",
            (pseudo, score, date, level),
        )
        self.connection.commit()

    def afficher_tout(self):
        res = self.cursor.execute("SELECT * FROM utilisateurs")
        print(res.fetchall())

    def changer_valeurs(self, user_id: int, pseudo: str, score: int, level: int):
        date = datetime.datetime.now().isoformat()
        self.cursor.execute(
            "UPDATE utilisateurs SET pseudo = ?, score = ?, date = ?, level = ? WHERE userId = ?",
            (pseudo, score, date, level, user_id),
        )
        self.connection.commit()

    def supprimer_valeurs(self, user_id: int):
        self.cursor.execute(
            "DELETE FROM utilisateurs WHERE userId = ?",
            (user_id,),
        )
        self.connection.commit()

    def close(self):
        self.connection.close()
    
    def recuperer_par_pseudo(self, pseudo: str):
        requete = """SELECT userId, score, level FROM utilisateurs WHERE pseudo = ?"""
        ligne = self.cursor.execute(requete, (pseudo,)).fetchone()
        return ligne

