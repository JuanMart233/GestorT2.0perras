import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from basedatos.database import Database
from models.modelo import Laboratorio, Reserva, Usuario, Objeto

class Controller:
    def __init__(self):
        self.db = Database()
        self.usuario_actual = None
        self.horarios_fijos = [
            "07:00 - 08:30",
            "08:30 - 10:00",
            "10:00 - 11:30",
            "11:30 - 13:30"
        ]

    # --- Usuarios ---
    def login(self, u, p):
        row = self.db.fetch_one("SELECT * FROM usuarios WHERE username=%s AND password=%s", (u, p))
        if row:
            self.usuario_actual = Usuario(row['username'], row['password'], row['rol'])
            return True
        return False

    def crear_usuario(self, username, password, rol):
        if self.db.fetch_one("SELECT id FROM usuarios WHERE username=%s", (username,)):
            raise ValueError("El nombre de usuario ya existe.")
        self.db.execute_query("INSERT INTO usuarios (username, password, rol) VALUES (%s, %s, %s)", (username, password, rol))
        return True

    # --- Laboratorios ---
    @property
    def laboratorios(self):
        rows = self.db.fetch_all("SELECT * FROM laboratorios")
        labs = []
        for r in rows:
            lab = Laboratorio(r['id'], r['nombre'])
            objetos = self.db.fetch_all("SELECT * FROM objetos WHERE laboratorio_id=%s", (r['id'],))
            lab.objetos = [Objeto(o['nombre'], o['cantidad_total'], o['cantidad_disponible']) for o in objetos]
            labs.append(lab)
        return labs

    def agregar_laboratorio(self, nombre):
        self.db.execute_query("INSERT INTO laboratorios (nombre) VALUES (%s)", (nombre,))

    def agregar_objeto(self, lab_id, nombre, cant):
        existing = self.db.fetch_one("SELECT id, cantidad_total, cantidad_disponible FROM objetos WHERE laboratorio_id=%s AND nombre=%s", (lab_id, nombre))
        if existing:
            nueva_total = existing['cantidad_total'] + cant
            nueva_disp = existing['cantidad_disponible'] + cant
            self.db.execute_query("UPDATE objetos SET cantidad_total=%s, cantidad_disponible=%s WHERE id=%s",
                                  (nueva_total, nueva_disp, existing['id']))
        else:
            self.db.execute_query("INSERT INTO objetos (laboratorio_id, nombre, cantidad_total, cantidad_disponible) VALUES (%s, %s, %s, %s)",
                                  (lab_id, nombre, cant, cant))

    # --- Reservas ---
    def consultar_disponibilidad(self, lab_id, fecha):
        rows = self.db.fetch_all("SELECT horario FROM reservas WHERE laboratorio_id=%s AND fecha=%s", (lab_id, fecha))
        ocupados = [r['horario'] for r in rows]
        return [h for h in self.horarios_fijos if h not in ocupados]

    def reservar_directo(self, lab_id, maestro, fecha, horario):
        self.db.execute_query("INSERT INTO reservas (laboratorio_id, maestro, fecha, horario) VALUES (%s, %s, %s, %s)",
                              (lab_id, maestro, fecha, horario))

    def asignar_objeto_alumno(self, res_id, alumno, nombre_obj):
        res = self.db.fetch_one("SELECT * FROM reservas WHERE id=%s", (res_id,))
        if not res:
            raise ValueError("ID de reserva no válido.")
        obj = self.db.fetch_one("SELECT * FROM objetos WHERE laboratorio_id=%s AND nombre=%s",
                                (res['laboratorio_id'], nombre_obj))
        if not obj or obj['cantidad_disponible'] <= 0:
            raise ValueError("Material no disponible o agotado.")
        self.db.execute_query("UPDATE objetos SET cantidad_disponible=%s WHERE id=%s",
                              (obj['cantidad_disponible'] - 1, obj['id']))
        self.db.execute_query("INSERT INTO asignaciones (reserva_id, alumno, objeto_nombre) VALUES (%s, %s, %s)",
                              (res_id, alumno, nombre_obj))
        return True
