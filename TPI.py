import csv
import time
import sys
import unicodedata

#VALIDACIONES
def validar_ingreso_numerico(numero):
    if not numero.isdigit():
        #isdigit() para validar si la entrada es de tipo numerico
        return False
    
    return True

def validar_ingreso_texto(texto):
    #funcion para validar entradas de texto
    #strip() para eliminar espacios al principio y al final del texto
    texto_limpio = texto.strip()
    if not texto_limpio.replace(" ", "").isalpha():
        #replace(" ", "") para eliminar los espacios en medio de las palabras
        #isalpha() para validar que la entrada sea solo de tipo alfabetico
        return False
    
    if texto_limpio.isdigit():
        return False
    
    return True

def remover_acentos(texto):
    nfkd_form = unicodedata.normalize('NFKD', texto)
    #normalize para normalizar palabras con acentos
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)])
    #esta funcion permite eliminar los caracteres especiales como acentos de las letras y asi retornamos palabras sin acentos para realizar las correspondientes validaciones


#LECTURA DE BASE DE DATOS
def lectura_inicial_de_datos(tipo_ruta):
    #Funcion reutilizable para leer los archivos CSV en base al tipo de ruta, se abre el correspondiente
    ruta = "./tp_oe/base_datos_empleados.txt" if tipo_ruta == "empleados" else "./tp_oe/base_datos_solicitud.txt"
    listado_de_datos = []
    
    with open(ruta, "r", encoding="utf-8") as archivo:
        lectura = csv.DictReader(archivo)
        for fila in lectura:
            nuevo_valor = {}
            for llave, valor in fila.items():
                nuevo_valor[llave.strip()] = valor.strip()
            listado_de_datos.append(nuevo_valor)

        return listado_de_datos
    

def guardado_de_datos(lista, tipo_ruta):
    ruta = "./tp_oe/base_datos_empleados.txt" if tipo_ruta == "empleados" else "./tp_oe/base_datos_solicitud.txt"

    if len(lista) == 0:
        #evaluamos si el listado esta vacio agregamos las llaves correspondientes de nuestro CSV
        columnas = ["empleado", "dias_disponibles", "ID_empleado"] if tipo_ruta == "empleado" else ["ID_solicitud", "ID_empleado", "dias_solicitados", "estado"]
    else:
        columnas = list(lista[0].keys())
    
    with open(ruta, "w", encoding="utf-8", newline="") as archivo:
        datos = csv.DictWriter(archivo, fieldnames=columnas)
        datos.writeheader()
        datos.writerows(lista)


#LOGICA
def solicitar_datos_empleado():
    while True:
        #bucle while para mantener al usuario dentro del bucle hasta que se cumpla la validación
        nombre = input(f"Ingresa tu nombre: ")
        if not validar_ingreso_texto(nombre):
            #si no cumple la validación mostramos mensaje
            print("Parece que ingresaste un dato que no es posible procesar \nIntenta de nuevo, esta vez usando solo letras!")
        else:
            return nombre
        

def solicitar_dias():
    while True:
        dias = input("días a solicitar: ")
        if not validar_ingreso_numerico(dias):
            print("Parece que ingresaste un dato que no es posible procesar \nIntenta de nuevo, esta vez usando solo números!")
        else:
            return int(dias)
        
        
def validacion_empleado(lista_empleados):
    while True:
        #Bucle para mantener al usuario hasta que la validacion del empleado se cumpla
        nombre = solicitar_datos_empleado()
        resultado = {}
        nombre_limpio = remover_acentos(nombre)

        for empleado in lista_empleados:
            #recorremos el listado con el bucle for
            if nombre_limpio.strip().lower() == remover_acentos(empleado['empleado'].strip().lower()):
                #se evalua si el nombre ingresado coincide con algun elemento del listado
                resultado = empleado

        puntos_suspensivos("Buscando tu información en la base de datos", 3)

        if resultado:
            print()
            return resultado
        else:
            print(f"\nEl empleado {nombre}, no está registrado en la base de datos \nRevisa los datos e intenta de nuevo!")
        


def validacion_saldo_empleado(empleado):
    print(f"Hola {empleado['empleado']}! \npara continuar la solicitud, ingresa los días que quieres tomar")
    
    while True:
        cantidad = solicitar_dias()

        #Condicional para evaluar el valor de dias ingresado por el usuario
        if cantidad == 0:
            print("La cantidad de días debe ser mayor a cero \nIntenta de nuevo!")
        elif cantidad > int(empleado['dias_disponibles']):
            puntos_suspensivos("Muy bien! Voy a revisar tu saldo primero", 1)
            print()
            print("Parece que ingresaste un número superior a tu saldo disponible")
            print(f"Tu saldo actual de días disponibles es: {empleado['dias_disponibles']} días")
            print("Intenta nuevamente")
        else:
            puntos_suspensivos("Muy bien! Voy a procesar tu solicitud", 4)
            return cantidad
        

def generar_nueva_solicitud(lista_solicitudes, empleado, cantidad):
    numero = len(lista_solicitudes) + 1
    #numero para onbtener la longitud del listado y sumarle uno para generar el ID
    id = f"SOL{numero:03d}"
    #tomamos el numero y le damos un formato de tipo 001 junto con una clave string de SOL referente a solicitud
    solicitud = {'ID_solicitud': id, 'ID_empleado': empleado['ID_empleado'], 'dias_solicitados': cantidad, 'estado': 'revisión'}
    #creamos el nuevo diccionario de solicitud con los datos correspondientes
    lista_solicitudes.append(solicitud)
    #agregamos la solicitud al listado

    print("Tu solicitud fue creada exitosamente!")
    print(f"Puedes obtener más información sobre el estado de tu solicitud")
    print(f"con el siguiente identificador: {solicitud['ID_solicitud']}")
    guardado_de_datos(lista_solicitudes, "solicitudes")


def actualizar_datos_empleado(lista_empleados, empleado, cantidad):
    dias_restantes = int(empleado['dias_disponibles']) - cantidad
    #calculo de los dias que le quedan al restar sus dias disponibles con los dias que se quiere tomar

    for elemento in lista_empleados:
        if elemento == empleado:
            #Recorremos el listado y si se consigue coincidencia guardamos el nuevo valor calculado
            elemento['dias_disponibles'] =  dias_restantes
    
    print("Si deseas generar una nueva solicitud, no dudes en ejecutarme nuevamente")
    guardado_de_datos(lista_empleados, "empleados")


#ANIMACIÓN
def puntos_suspensivos(mensaje, ciclos):
    for _ in range(ciclos):
        #recorremos el rango de ciclo
        for puntos in [".", "..", "...", "   "]:
            #creamos un listado de puntos que simulen dibujen la animación
            #\r permite impirmir en pantalla sin el salto de linea
            sys.stdout.write(f"\r{mensaje} {puntos}")
            sys.stdout.flush()
            time.sleep(0.3)
            #sleep pausa la ejecucion por N tiempo para simular la lectura de datos o tiempos de respuesta
    print()


def ejecutar_gestor():
    listado_empleados = lectura_inicial_de_datos("empleados")
    estado = "INICIO"

    if len(listado_empleados) == 0:
        #En caso que el listado de empleados este vacio, el programa se cierra y mostramos mensaje
        print("Error: Ocurrio un error al obtener la información de la base de datos. \nIntente nuevamente!")
        estado = "FINALIZADO"
    
    while estado != "FINALIZADO":

        if estado == "INICIO":
            print("--- BIENVENIDO ---")
            print("Hola, soy Gesti, te voy a ayudar con tu solicitud")
            print("Primero, ingresa tu nombre completo")
            estado = "VALIDACION_EMPLEADO"
        elif estado == "VALIDACION_EMPLEADO":
            datos_solicitudes = lectura_inicial_de_datos("solicitudes")
            empleado = validacion_empleado(listado_empleados)

            if empleado:
                estado = "SOLICITANDO_DIAS"

        elif estado == "SOLICITANDO_DIAS":
            cantidad_solicitada = validacion_saldo_empleado(empleado)
            estado = "VALIDACION_DIAS"

        elif estado == "VALIDACION_DIAS":
            if cantidad_solicitada == 0:
                estado = "SOLICITANDO_DIAS"
            elif cantidad_solicitada > int(empleado['dias_disponibles']):
                estado = "SOLICITANDO_DIAS"
            else:
                estado = "REGISTRAR_SOLICITUD"
        
        elif estado == "REGISTRAR_SOLICITUD":
            generar_nueva_solicitud(datos_solicitudes, empleado, cantidad_solicitada)
            actualizar_datos_empleado(listado_empleados, empleado, cantidad_solicitada)
            estado = "FINALIZADO"

    print("Hasta luego!")

ejecutar_gestor()
