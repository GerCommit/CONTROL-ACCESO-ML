from screens.main_screen import MainScreen
from reconocimiento.reconocimiento import cargar_embeddings


if __name__ == "__main__":

    cargar_embeddings()

    
    app = MainScreen()
    app.mainloop()
