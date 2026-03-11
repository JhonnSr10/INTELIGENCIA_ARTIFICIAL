import heapq
from datetime import datetime, timedelta
import time

class SistemaTransporteInteligente:
    def __init__(self):
        # Base de conocimiento (reglas lógicas)
        self.estaciones = {}
        self.conexiones = {}  # Grafo de conexiones
        self.lineas = {}      # Información de líneas de transporte
        self.horarios = {}     # Horarios de las rutas
        self.tarifas = {}      # Tarifas por trayecto
        
    def inicializar_sistema(self):
        """Inicializa la base de conocimiento del sistema"""
        
        # Estaciones principales del sistema (Bogotá - TransMilenio como ejemplo)
        self.estaciones = {
            'portal_norte': {'nombre': 'Portal Norte', 'ubicacion': (4.758, -74.045)},
            'calle_100': {'nombre': 'Calle 100', 'ubicacion': (4.700, -74.045)},
            'calle_72': {'nombre': 'Calle 72', 'ubicacion': (4.660, -74.055)},
            'calle_45': {'nombre': 'Calle 45', 'ubicacion': (4.630, -74.065)},
            'av_39': {'nombre': 'Av. 39', 'ubicacion': (4.620, -74.070)},
            'calle_26': {'nombre': 'Calle 26', 'ubicacion': (4.610, -74.075)},
            'portal_sur': {'nombre': 'Portal Sur', 'ubicacion': (4.530, -74.125)},
            'hospitales': {'nombre': 'Hospitales', 'ubicacion': (4.570, -74.090)},
            'centro': {'nombre': 'Centro', 'ubicacion': (4.600, -74.080)},
            'portal_80': {'nombre': 'Portal 80', 'ubicacion': (4.700, -74.120)},
            'minuto_dios': {'nombre': 'Minuto de Dios', 'ubicacion': (4.720, -74.100)},
        }
        
        # Líneas de transporte
        self.lineas = {
            'A': {'nombre': 'Línea A - Caracas', 'color': 'Rojo', 'velocidad_promedio': 30},
            'B': {'nombre': 'Línea B - Autonorte', 'color': 'Azul', 'velocidad_promedio': 35},
            'C': {'nombre': 'Línea C - Suba', 'color': 'Verde', 'velocidad_promedio': 28},
            'D': {'nombre': 'Línea D - Calle 80', 'color': 'Naranja', 'velocidad_promedio': 32},
        }
        
        # Conexiones entre estaciones (reglas lógicas de conectividad)
        self.conexiones = {
            'portal_norte': [('calle_100', 8, 'B'), ('minuto_dios', 12, 'C')],
            'calle_100': [('portal_norte', 8, 'B'), ('calle_72', 6, 'B'), ('minuto_dios', 5, 'C')],
            'calle_72': [('calle_100', 6, 'B'), ('calle_45', 7, 'A'), ('portal_80', 15, 'D')],
            'calle_45': [('calle_72', 7, 'A'), ('av_39', 3, 'A'), ('centro', 5, 'A')],
            'av_39': [('calle_45', 3, 'A'), ('calle_26', 4, 'A')],
            'calle_26': [('av_39', 4, 'A'), ('centro', 3, 'A'), ('hospitales', 8, 'A')],
            'hospitales': [('calle_26', 8, 'A'), ('portal_sur', 10, 'A')],
            'portal_sur': [('hospitales', 10, 'A')],
            'centro': [('calle_45', 5, 'A'), ('calle_26', 3, 'A'), ('portal_80', 20, 'D')],
            'portal_80': [('centro', 20, 'D'), ('calle_72', 15, 'D'), ('minuto_dios', 10, 'D')],
            'minuto_dios': [('portal_80', 10, 'D'), ('calle_100', 5, 'C'), ('portal_norte', 12, 'C')],
        }
        
        # Tarifas por línea
        self.tarifas = {
            'A': 2700,
            'B': 2700,
            'C': 2700,
            'D': 2700,
            'transbordo': 0  # Transbordo gratis dentro de 90 minutos
        }
        
        # Horarios de operación (en minutos desde medianoche)
        self.horarios = {
            'A': {'inicio': 4*60, 'fin': 23*60, 'frecuencia': 5},
            'B': {'inicio': 4*30, 'fin': 23*60, 'frecuencia': 6},
            'C': {'inicio': 4*60, 'fin': 22*60, 'frecuencia': 7},
            'D': {'inicio': 4*60, 'fin': 23*60, 'frecuencia': 5},
        }
    
    def calcular_distancia_real(self, estacion1, estacion2):
        """Calcula la distancia real entre dos estaciones (simulado)"""
        # En un sistema real, usarías coordenadas GPS
        return abs(self.estaciones[estacion1]['ubicacion'][0] - 
                  self.estaciones[estacion2]['ubicacion'][0]) * 111  # Aproximación en km
    
    def calcular_tiempo_viaje(self, origen, destino, hora_actual=None):
        """Calcula el tiempo de viaje entre estaciones considerando hora del día"""
        if hora_actual is None:
            hora_actual = datetime.now()
        
        hora_minutos = hora_actual.hour * 60 + hora_actual.minute
        
        for conexion in self.conexiones.get(origen, []):
            if conexion[0] == destino:
                distancia_minutos = conexion[1]
                linea = conexion[2]
                
                # Factor de congestión basado en hora del día
                if 7*60 <= hora_minutos <= 9*60:  # Hora pico mañana
                    factor_congestion = 1.5
                elif 17*60 <= hora_minutos <= 19*60:  # Hora pico tarde
                    factor_congestion = 1.6
                elif 12*60 <= hora_minutos <= 14*60:  # Hora almuerzo
                    factor_congestion = 1.2
                else:
                    factor_congestion = 1.0
                
                return distancia_minutos * factor_congestion
        
        return float('inf')
    
    def a_estrella(self, inicio, fin, hora_actual=None):
        """
        Algoritmo A* para encontrar la mejor ruta
        Combina tiempo real con heurística de distancia
        """
        if inicio not in self.estaciones or fin not in self.estaciones:
            return None
        
        # Nodos abiertos: (f_score, g_score, nodo, camino, tiempo_espera)
        open_set = [(0, 0, inicio, [inicio], [], 0)]
        closed_set = set()
        g_score = {inicio: 0}
        f_score = {inicio: self.calcular_distancia_real(inicio, fin) / 20}  # Heurística
        
        while open_set:
            f_actual, g_actual, actual, camino, lineas_usadas, tiempo_total = heapq.heappop(open_set)
            
            if actual == fin:
                return {
                    'ruta': camino,
                    'tiempo_total': tiempo_total,
                    'lineas': lineas_usadas,
                    'transbordos': len(set(lineas_usadas)) - 1 if lineas_usadas else 0
                }
            
            if actual in closed_set:
                continue
                
            closed_set.add(actual)
            
            for vecino, tiempo_base, linea in self.conexiones.get(actual, []):
                if vecino in closed_set:
                    continue
                
                # Calcular tiempo real considerando congestión
                tiempo_viaje = self.calcular_tiempo_viaje(actual, vecino, hora_actual)
                
                # Tiempo de espera por el bus (simulado)
                tiempo_espera = self.horarios[linea]['frecuencia'] / 2
                
                # Penalización por transbordo
                if lineas_usadas and lineas_usadas[-1] != linea:
                    tiempo_espera += 5  # 5 minutos adicionales por transbordo
                
                nuevo_g = g_actual + tiempo_viaje + tiempo_espera
                nuevo_tiempo_total = tiempo_total + tiempo_viaje + tiempo_espera
                
                if vecino not in g_score or nuevo_g < g_score[vecino]:
                    g_score[vecino] = nuevo_g
                    heuristica = self.calcular_distancia_real(vecino, fin) / 25
                    nuevo_f = nuevo_g + heuristica
                    
                    nuevas_lineas = lineas_usadas + [linea]
                    nuevo_camino = camino + [vecino]
                    
                    heapq.heappush(open_set, (nuevo_f, nuevo_g, vecino, nuevo_camino, 
                                             nuevas_lineas, nuevo_tiempo_total))
        
        return None
    
    def obtener_tarifa_total(self, lineas_usadas):
        """Calcula la tarifa total del viaje"""
        if not lineas_usadas:
            return 0
        
        lineas_unicas = set(lineas_usadas)
        # Primer viaje paga tarifa completa, transbordos gratis dentro de 90 min
        return self.tarifas[lineas_usadas[0]] + (len(lineas_unicas) - 1) * self.tarifas['transbordo']
    
    def recomendar_mejor_horario(self, inicio, fin):
        """Recomienda el mejor horario para viajar"""
        horarios_recomendados = []
        
        for hora in [6, 9, 12, 15, 18, 21]:
            hora_actual = datetime.now().replace(hour=hora, minute=0)
            resultado = self.a_estrella(inicio, fin, hora_actual)
            
            if resultado:
                horarios_recomendados.append({
                    'hora': hora,
                    'tiempo': resultado['tiempo_total'],
                    'transbordos': resultado['transbordos']
                })
        
        # Ordenar por tiempo de viaje
        horarios_recomendados.sort(key=lambda x: x['tiempo'])
        return horarios_recomendados[:3]
    
    def interfaz_usuario(self):
        """Interfaz interactiva para el usuario"""
        print("="*60)
        print("🚌 SISTEMA INTELIGENTE DE TRANSPORTE MASIVO 🚌")
        print("="*60)
        
        # Mostrar estaciones disponibles
        print("\n📍 ESTACIONES DISPONIBLES:")
        for i, (key, estacion) in enumerate(self.estaciones.items(), 1):
            print(f"{i:2d}. {estacion['nombre']} ({key})")
        
        try:
            # Seleccionar origen
            while True:
                print("\n" + "-"*40)
                origen_input = input("🟢 Ingrese estación de origen (nombre o código): ").strip().lower()
                
                # Buscar por nombre o código
                origen = None
                for key, estacion in self.estaciones.items():
                    if (origen_input == key.lower() or 
                        origen_input in estacion['nombre'].lower()):
                        origen = key
                        break
                
                if origen:
                    break
                print("❌ Estación no encontrada. Intente nuevamente.")
            
            # Seleccionar destino
            while True:
                print("\n" + "-"*40)
                destino_input = input("🔴 Ingrese estación de destino (nombre o código): ").strip().lower()
                
                destino = None
                for key, estacion in self.estaciones.items():
                    if (destino_input == key.lower() or 
                        destino_input in estacion['nombre'].lower()):
                        destino = key
                        break
                
                if destino:
                    if destino != origen:
                        break
                    print("❌ El destino debe ser diferente al origen.")
                else:
                    print("❌ Estación no encontrada. Intente nuevamente.")
            
            print("\n" + "="*60)
            print("🔄 BUSCANDO MEJOR RUTA...")
            print("="*60)
            
            # Simular tiempo de búsqueda
            time.sleep(1.5)
            
            # Calcular mejor ruta
            hora_actual = datetime.now()
            resultado = self.a_estrella(origen, destino, hora_actual)
            
            if resultado:
                # Mostrar resultados
                print("\n✅ RUTA ENCONTRADA:")
                print(f"   Desde: {self.estaciones[origen]['nombre']}")
                print(f"   Hasta: {self.estaciones[destino]['nombre']}")
                print(f"   Hora actual: {hora_actual.strftime('%H:%M')}")
                
                print("\n🗺️  MEJOR RUTA:")
                print("-"*40)
                
                for i, estacion in enumerate(resultado['ruta']):
                    if i < len(resultado['lineas']):
                        linea = resultado['lineas'][i]
                        linea_info = self.lineas[linea]
                        icono = "⏹️" if i == 0 else ("🔴" if i == len(resultado['ruta'])-1 else "⏩")
                        
                        print(f"   {icono} {self.estaciones[estacion]['nombre']}")
                        
                        if i < len(resultado['ruta'])-1:
                            if i > 0 and resultado['lineas'][i] != resultado['lineas'][i-1]:
                                print(f"      ⚠️  Transbordo a Línea {linea} ({linea_info['nombre']})")
                            else:
                                print(f"      🚆 Línea {linea}")
                    else:
                        print(f"   🏁 {self.estaciones[estacion]['nombre']}")
                
                print("-"*40)
                print(f"⏱️  Tiempo estimado: {resultado['tiempo_total']:.1f} minutos")
                print(f"🔄 Transbordos: {resultado['transbordos']}")
                
                tarifa = self.obtener_tarifa_total(resultado['lineas'])
                print(f"💰 Tarifa estimada: ${tarifa:,.0f} COP")
                
                # Recomendar mejores horarios
                print("\n" + "="*60)
                print("⏰ MEJORES HORARIOS PARA VIAJAR:")
                print("="*60)
                
                mejores_horarios = self.recomendar_mejor_horario(origen, destino)
                
                for i, horario in enumerate(mejores_horarios, 1):
                    print(f"\n{i}. {horario['hora']:02d}:00 horas")
                    print(f"   ⏱️  Tiempo: {horario['tiempo']:.1f} minutos")
                    print(f"   🔄 Transbordos: {horario['transbordos']}")
                    
                    if horario['hora'] in [7,8,9,17,18,19]:
                        print("   ⚠️  Hora pico - posible congestión")
                    else:
                        print("   ✅ Hora valle - menor congestión")
            
            else:
                print("\n❌ No se encontró una ruta entre estas estaciones.")
                print("   Verifique que ambas estaciones existan en el sistema.")
            
        except KeyboardInterrupt:
            print("\n\n👋 Gracias por usar el sistema. ¡Hasta luego!")
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
            print("   Por favor, intente nuevamente.")
        
        print("\n" + "="*60)
        input("Presione ENTER para salir...")

def main():
    """Función principal del sistema"""
    sistema = SistemaTransporteInteligente()
    sistema.inicializar_sistema()
    
    while True:
        sistema.interfaz_usuario()
        
        print("\n" + "="*60)
        continuar = input("¿Desea realizar otra consulta? (s/n): ").strip().lower()
        if continuar != 's':
            print("\n👋 ¡Gracias por usar el sistema de transporte inteligente!")
            break

if __name__ == "__main__":
    main()