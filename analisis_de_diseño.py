from abc import ABC, abstractmethod

class Solicitud:
    def __init__(self, ip, credenciales, datos):
        self.ip = ip
        self.credenciales = credenciales
        self.datos = datos

class Manejador(ABC):
    def __init__(self):
        self._siguiente_manejador = None

    def establecer_siguiente(self, manejador):
        self._siguiente_manejador = manejador
        return manejador

    @abstractmethod
    def verificar(self, solicitud):
        if self._siguiente_manejador:
            return self._siguiente_manejador.verificar(solicitud)
        return True

class ManejadorCache(Manejador):
    def __init__(self):
        super().__init__()
        self._cache = {}

    def verificar(self, solicitud):
        print("0. Validando caché...")
        clave_cache = f"{solicitud.ip}:{solicitud.credenciales.get('usuario')}:{str(solicitud.datos)}"
        
        if clave_cache in self._cache:
            print("   => Respuesta encontrada en caché, se retorna directamente.")
            return True
            
        print("   => No hay respuesta en caché, procesando solicitud...")
        
        es_exitoso = super().verificar(solicitud)
        if es_exitoso:
            self._cache[clave_cache] = "respuesta_exitosa"
            
        return es_exitoso

class ManejadorAutenticacion(Manejador):
    def __init__(self, usuarios):
        super().__init__()
        self._usuarios = usuarios

    def verificar(self, solicitud):
        usuario = solicitud.credenciales.get("usuario", "")
        contrasena = solicitud.credenciales.get("contrasena", "")

        print("1. Verificando autenticación...")
        
        if usuario not in self._usuarios or self._usuarios[usuario] != contrasena:
            print("   => Error: El usuario o contraseña son incorrectos.")
            return False
        
        if usuario.startswith("admin"):
            print("   => Autenticación exitosa. Bienvenido, Administrador")
        else:
            print("   => Autenticación exitosa para el usuario.")
            
        return super().verificar(solicitud)

class ManejadorControlFrecuencia(Manejador):
    def __init__(self, limite_solicitudes):
        super().__init__()
        self._limite_solicitudes = limite_solicitudes
        self._solicitudes_por_ip = {}

    def verificar(self, solicitud):
        print("2. Validando límite de solicitudes (Throttling)...")
        ip = solicitud.ip
        self._solicitudes_por_ip[ip] = self._solicitudes_por_ip.get(ip, 0) + 1
        
        if self._solicitudes_por_ip[ip] > self._limite_solicitudes:
            print(f"   => Error: El límite de solicitudes se ha excedido para la IP {ip}.")
            return False
            
        print("   => Límite de solicitudes correcto.")
        return super().verificar(solicitud)

class ManejadorValidacion(Manejador):
    def verificar(self, solicitud):
        print("3. Validando y saneando datos...")
        if not solicitud.datos or "detalles_orden" not in solicitud.datos:
            print("   => Error: Los datos de la orden están vacíos o son inválidos.")
            return False
        print("   => Datos validados correctamente.")
        return super().verificar(solicitud)

class SistemaDeOrdenes:
    def crear_orden(self, solicitud):
        usuario = solicitud.credenciales.get('usuario')
        print(f"✅ Orden creada exitosamente para el usuario {usuario} =D =D =D \n")



if __name__ == "__main__":
    
    sistema_ordenes = SistemaDeOrdenes()
    BD_USUARIOS = {"adminCamilo": "admin123", "Camilo": "usuario123"}
    
    manejador_cache = ManejadorCache()
    manejador_autenticacion = ManejadorAutenticacion(usuarios=BD_USUARIOS)
    manejador_throttling = ManejadorControlFrecuencia(limite_solicitudes=3)
    manejador_validacion = ManejadorValidacion()
    
    cadena_de_verificacion = manejador_cache
    manejador_cache.establecer_siguiente(manejador_throttling).establecer_siguiente(manejador_autenticacion).establecer_siguiente(manejador_validacion)
    #manejador_cache.establecer_siguiente(manejador_autenticacion).establecer_siguiente(manejador_throttling).establecer_siguiente(manejador_validacion)
    
    print("CASO 1: Solicitud de usuario válida y exitosa")
    solicitud1 = Solicitud("192.168.1.1", {"usuario": "Camilo", "contrasena": "usuario123"}, {"detalles_orden": "Laptop_X1"})
    if cadena_de_verificacion.verificar(solicitud1):
        sistema_ordenes.crear_orden(solicitud1)
    
    print("CASO 2: Solicitud con contraseña incorrecta ---")
    solicitud2 = Solicitud("192.168.1.2", {"usuario": "Camilo", "contrasena": "contrasena_incorrecta"}, {"detalles_orden": "Mouse_G5"})
    if cadena_de_verificacion.verificar(solicitud2):
        sistema_ordenes.crear_orden(solicitud2)
    else:
        print(">> La solicitud fue rechazada por la cadena de verificación (Contraseña incorrecta).\n")

    print("CASO 3: Solicitud de Administrador (pasa todas las verificaciones)")
    solicitud3 = Solicitud("10.0.0.1", {"usuario": "adminCamilo", "contrasena": "admin123"}, {"detalles_orden": "Servidor_Rack"})
    if cadena_de_verificacion.verificar(solicitud3):
        sistema_ordenes.crear_orden(solicitud3)

    print("CASO 4: Abuso de IP (falla en Control de Frecuencia) ---")
    ip_abusiva = "8.8.8.8"
    for i in range(4):
        print(f"\nIntento {i+1} desde la IP {ip_abusiva}")
        solicitud4 = Solicitud(ip_abusiva, {"usuario": "Camilo", "contrasena": "contrasena_incorrecta"}, {"detalles_orden": "Teclado"})
        if not cadena_de_verificacion.verificar(solicitud4):
              print("\n>> La solicitud fue rechazada por la cadena de verificación.")

    print("CASO 5: Solicitud en Caché ---")
    print("\nPrimer intento (no cacheado):")
    solicitud5 = Solicitud("200.20.10.5", {"usuario": "Camilo", "contrasena": "usuario123"}, {"detalles_orden": "Monitor_4K"})
    if cadena_de_verificacion.verificar(solicitud5):
        sistema_ordenes.crear_orden(solicitud5) 
    print("\nSegundo intento (debería estar cacheado):")
    if cadena_de_verificacion.verificar(solicitud5):
        print("\n>> La respuesta fue entregada por el caché sin procesar la orden de nuevo.")