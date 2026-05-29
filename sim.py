import time, random
import matplotlib.pyplot as plt

#codigo general para todas las simulaciones elemaooo

def main():
    #men principal de seleccionar simulacion
    print("""Selector de Simulaciones
          1: presion
          2: nivel
          3: flujo
          0: salir""")
    simIndex = input()

    # salir del simulador
    if simIndex == "0":
        exit()

    print("Variar setpoint?")
    doRandomSetpoint = input()
    
    # switch de simulaciones
    match simIndex:
        case "1":
            timeSteps, varValues, controlValues, setpointValues = simulator(1.5, 0.3, 50, 20, 2, doRandomSetpoint)
            variableName = "Presión (psi)"
        case "2":
            timeSteps, varValues, controlValues, setpointValues = simulator(12, 0, 2, 150, 1, doRandomSetpoint)
            variableName = "Nivel (m)"
        case "3":
            timeSteps, varValues, controlValues, setpointValues = simulator(0.3, 0.7, 10, 10, 2, doRandomSetpoint)
            variableName = "Flujo (m^3/h)"
        case _:
    # primero se incrementa el kp poco a poco
    # luego de que se encuentre uno ideal/estable, se aumenta el ki
    # luego de que se encuentre uno ideal/estable, se aumenta

            print("Simulacion no existe")
            return

    # slop parte sacada de ia honestamente Y MODIFICADO
    plt.figure(figsize=(16, 6))
    plt.subplot(2, 1, 1)
    plt.plot(timeSteps, varValues, label=variableName)
    plt.plot(timeSteps, setpointValues, label='Setpoint', linestyle='--')
    plt.xlabel('Tiempo')
    plt.ylabel(variableName)
    plt.title(f'{variableName} vs Setpoint')
    plt.legend()

    plt.subplot(2, 1, 2)
    plt.plot(timeSteps, controlValues, label='Salida de Control')
    plt.xlabel('Tiempo')
    plt.ylabel('Control')
    plt.title('Control vs Tiempo')
    plt.legend()

    plt.tight_layout()
    plt.show()

# funcion pid: agarra el error anterior y la suma de las integrales anteriores para calcular la ganancia
# claro que ademas del setpoint que buscamos, la variable a modificar, los valores kn y delta tiempo
def pid(setpoint, variable, kp, ki, kd, prevError, integral, dt):
    error = setpoint - variable
    integral += error * dt
    derivative = (error - prevError) / dt
    control = (kp * error + ki * integral + kd * derivative)
    
    #los que camplean (gracias por el fix sitio random)
    control = max(0.0, min(100.0, control))

    return control, error, integral

# simulador como tal. Toma momentum (tau en funcion diferencial de segundo grado), damping (zeta en lo mismo),
# el setpoint que buscamos y si se activo lo de modificar la variable en cierto punto
def simulator(momentum, damping, setpoint, endTime, order, doRandomSetpoint):
    variable = 0 #random.randint(1, 100)
    speed = 0
    acceleration = 0
    
    # input de las variables
    try:
        kp = float(input("Valor KP: "))
        ki = float(input("Valor KI: "))
        kd = float(input("Valor KD: "))
    except:
        print("Uno de los valores fue incorrecto")
        kp = ki = kd = 0

    prevError = 0
    integral = 0
    dt = 0.005

    timeSteps = []
    varValues = []
    controlValues = []
    setpointValues = []
    
    

    # aqui me decidi por implementar un sistema de presion de segundo orden porque honestamente me estaba dando muy preciso
    # despues de horas de analisis, esto era necesario xd
    for i in range(int(1/dt*endTime)):  # simulador
        control, error, integral = pid(setpoint, variable, kp, ki, kd, prevError, integral, dt)


        if order == 2:
            acceleration = (control - variable - (2 * momentum * damping * speed)) / (momentum ** 2)
            speed += acceleration * dt
            variable += speed * dt

        if order == 1:
            speed = (control - variable) / momentum
            variable += speed * dt

        
        prevError = error
        
        timeSteps.append(i * dt)
        varValues.append(variable)
        controlValues.append(control)
        setpointValues.append(setpoint)
        
        # si se quiere variar el setpoint en el tiempo
        if ((i+1) % (1/dt*endTime / 2))  == 0:
            if doRandomSetpoint == "1":
                setpoint = random.randint(1, 100)
    
    return timeSteps, varValues, controlValues, setpointValues

while True:
    main()
