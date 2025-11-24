import numpy as np

class Banco:
    def __init__(self, available, max_demand, allocation):
        self.available = np.array(available) # Recursos disponibles en el sistema
        self.max = np.array(max_demand)      # Matriz de demanda máxima por proceso
        self.allocation = np.array(allocation) # Matriz de asignación actual
        self.n_procesos = len(allocation)
        self.m_recursos = len(available)
        
        # Need = Max - Allocation
        self.need = self.max - self.allocation
        print(f"--- Sistema Iniciado ---\nRecursos Disponibles: {self.available}")

    def es_seguro(self):
        work = self.available.copy()
        finish = [False] * self.n_procesos
        
        secuencia_segura = []

        # Buscamos procesos que se pueda satisfacer repetidamente
        while True:
            encontrado_en_ronda = False
            
            for i in range(self.n_procesos):
                if not finish[i] and np.all(self.need[i] <= work):
                    
                    # Podemos satisfacer a este proceso
                    # Asumimos que termina, libera sus recursos y nos los devuelve.
                    work += self.allocation[i]
                    
                    # Lo marcamos como terminado si es true
                    finish[i] = True
                    secuencia_segura.append(i)
                    
                    # Encontramos a alguien en esta vuelta?
                    encontrado_en_ronda = True
            
            # Si dimos una vuelta completa y no pudimos satisfacer a NADIE nuevo, se detiene.
            if not encontrado_en_ronda:
                break

        # Si todos los procesos tienen finish == True, el estado es SEGURO
        if all(finish):
            return True, secuencia_segura
        else:
            return False, []


    def solicitar_recursos(self, proceso_id, vector_solicitud):
        request = np.array(vector_solicitud)
        
        print(f"\n[Proceso {proceso_id}] solicita: {request}")

        # 1. Validar si Request <= Need (es decir, no puede pedir más de lo que tiene)
        if not np.all(request <= self.need[proceso_id]):
            print("ERROR: El proceso pide más recursos de su demanda máxima.")
            return False

        # 2. Validar si hay recursos disponibles.
        if not np.all(request <= self.available):
            print("ESPERA: No hay recursos suficientes disponibles ahora mismo.")
            return False

        # 3: Procede a simular
        self.available -= request
        self.allocation[proceso_id] += request
        self.need[proceso_id] -= request

        # 4: Ejecutar algoritmo de seguridad
        seguro, secuencia = self.es_seguro()

        if seguro:
            print(f"APROBADO: El sistema permanece en estado seguro. Secuencia: {secuencia}")
            return True
        else:
            # 5: Si no es seguro, se revierte los cambios (Rollback)
            self.available += request
            self.allocation[proceso_id] -= request
            self.need[proceso_id] += request
            print("DENEGADO: Otorgar los recursos llevaría a un estado inseguro (posible deadlock).")
            return False

available_inicial = [3, 3, 2]

#P0,P1,P2,P3,P4;
max_inicial = [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
]


allocation_inicial = [
#P0,P1,P2,P3,P4;
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2]
]

# Ejecutar el Banco
banco = Banco(available_inicial, max_inicial, allocation_inicial)

# 1. Verificar estado inicial
print("¿Estado inicial seguro?", banco.es_seguro()[0])

# 2. Petición Segura (P1 pide 1,0,2)
banco.solicitar_recursos(1, [1, 0, 2])

# 3. Petición Insegura (P4 pide 3,3,0) -> Proceso rechazado
banco.solicitar_recursos(4, [3, 3, 0])

# 4. Petición Denegada (hay suficiente para cumplir, pero el servidor se queda vacio) 
banco.solicitar_recursos(4, [2, 3, 0])