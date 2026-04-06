import boto3
from botocore.exceptions import ClientError, NoCredentialsError, EndpointConnectionError


REGION = "us-east-1"  # Cambia a us-west-2 si tu laboratorio lo requiere


def obtener_cliente_ec2(region):
    """
    Crea y devuelve el cliente de EC2 para la región indicada.
    """
    return boto3.client("ec2", region_name=region)


def listar_instancias(ec2):
    """
    Lista todas las instancias EC2 de la región y muestra su estado actual.
    """
    try:
        response = ec2.describe_instances()

        instancias_encontradas = False

        for reservation in response.get("Reservations", []):
            for instance in reservation.get("Instances", []):
                instancias_encontradas = True
                instance_id = instance.get("InstanceId", "N/A")
                state = instance.get("State", {}).get("Name", "Desconocido")

                # Obtener nombre si existe en tags
                nombre = "Sin nombre"
                for tag in instance.get("Tags", []):
                    if tag.get("Key") == "Name":
                        nombre = tag.get("Value")
                        break

                print(f"ID: {instance_id} | Nombre: {nombre} | Estado: {state}")

        if not instancias_encontradas:
            print("No se encontraron instancias en esta región.")

    except NoCredentialsError:
        print("Error: no se encontraron credenciales de AWS configuradas.")
    except EndpointConnectionError:
        print(f"Error: no se pudo conectar al endpoint de la región {REGION}.")
    except ClientError as e:
        print(f"Error de AWS al listar instancias: {e}")
    except Exception as e:
        print(f"Error inesperado al listar instancias: {e}")


def iniciar_instancia(ec2, instancia_id):
    """
    Inicia una instancia EC2 si está detenida.
    """
    try:
        response = ec2.describe_instances(InstanceIds=[instancia_id])

        estado_actual = response["Reservations"][0]["Instances"][0]["State"]["Name"]

        if estado_actual == "running":
            print(f"La instancia {instancia_id} ya está en ejecución.")
            return

        if estado_actual in ["pending", "stopping", "shutting-down", "terminated"]:
            print(f"No se puede iniciar la instancia {instancia_id} porque está en estado: {estado_actual}")
            return

        ec2.start_instances(InstanceIds=[instancia_id])
        print(f"Instancia {instancia_id} iniciada correctamente.")

    except NoCredentialsError:
        print("Error: no se encontraron credenciales de AWS configuradas.")
    except ClientError as e:
        print(f"Error de AWS al iniciar la instancia: {e}")
    except Exception as e:
        print(f"Error inesperado al iniciar la instancia: {e}")


def detener_instancia(ec2, instancia_id):
    """
    Detiene una instancia EC2 si está en ejecución.
    """
    try:
        response = ec2.describe_instances(InstanceIds=[instancia_id])

        estado_actual = response["Reservations"][0]["Instances"][0]["State"]["Name"]

        if estado_actual == "stopped":
            print(f"La instancia {instancia_id} ya está detenida.")
            return

        if estado_actual in ["pending", "stopping", "shutting-down", "terminated"]:
            print(f"No se puede detener la instancia {instancia_id} porque está en estado: {estado_actual}")
            return

        ec2.stop_instances(InstanceIds=[instancia_id])
        print(f"Instancia {instancia_id} detenida correctamente.")

    except NoCredentialsError:
        print("Error: no se encontraron credenciales de AWS configuradas.")
    except ClientError as e:
        print(f"Error de AWS al detener la instancia: {e}")
    except Exception as e:
        print(f"Error inesperado al detener la instancia: {e}")


def menu():
    """
    Menú simple para seleccionar acciones.
    """
    ec2 = obtener_cliente_ec2(REGION)

    while True:
        print("\n--- MENÚ EC2 ---")
        print("1. Listar instancias")
        print("2. Iniciar una instancia")
        print("3. Detener una instancia")
        print("4. Salir")

        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            listar_instancias(ec2)

        elif opcion == "2":
            instancia_id = input("Ingresa el ID de la instancia a iniciar: ").strip()
            iniciar_instancia(ec2, instancia_id)

        elif opcion == "3":
            instancia_id = input("Ingresa el ID de la instancia a detener: ").strip()
            detener_instancia(ec2, instancia_id)

        elif opcion == "4":
            print("Saliendo del programa.")
            break

        else:
            print("Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    menu()
