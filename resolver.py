from PIL import Image
from pytesseract import *
import re
import math

pytesseract.tesseract_cmd = r"C:\Users\PC\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

def preprocesar_expresion(texto):
    expr = texto.strip()

    expr = expr.replace(' ', '').replace('\n', '')

    expr = expr.replace('–', '-').replace('—', '-').replace('−', '-')

    expr = re.sub(r'[^0-9+\-*/=.^√VvxX()\[\]{}×÷]', '', expr)
    expr = expr.replace('×', '*').replace('÷', '/')

    expr = re.sub(r'[Vv](\d+)', r'math.sqrt(\1)', expr)
    expr = re.sub(r'[Vv]\(', r'math.sqrt(', expr)
    expr = re.sub(r'√(\d+)', r'math.sqrt(\1)', expr)
    expr = re.sub(r'√\(', r'math.sqrt(', expr)

    expr = re.sub(r'(\d)x(\d)', r'\1*\2', expr)
    expr = expr.replace('--', '+').replace('+-', '-')
    expr = expr.replace('-+', '-').replace('++', '+')
    expr = expr.replace('[', '(').replace(']', ')')
    expr = expr.replace('{', '(').replace('}', ')')
    expr = expr.replace('^', '**')

    expr = re.sub(r'(\d)(math\.sqrt)', r'\1*math.sqrt', expr)
    expr = re.sub(r'\)(math\.sqrt)', r')*math.sqrt', expr)
    expr = re.sub(r'(\d)\(', r'\1*(', expr)
    expr = re.sub(r'\)(\d)', r')*\1', expr)

    return expr

def mostrar_pasos(expresion_raw):
    expr = expresion_raw.split('=')[0].strip()
    pasos = [expr]

    expr_proc = preprocesar_expresion(expr)

    patron = re.compile(r'\(([^()]+)\)')
    expr_actual = expr_proc

    for _ in range(20):
        match = patron.search(expr_actual)
        if not match:
            break

        contenido = match.group(1)
        try:
            valor = eval(contenido, {"__builtins__": {}}, {"math": math})
            if isinstance(valor, float):
                valor = round(valor, 10)
                if valor == int(valor):
                    valor = int(valor)
                else:
                    valor = round(valor, 4)

            expr_actual = expr_actual[:match.start()] + str(valor) + expr_actual[match.end():]
            paso_legible = expr_actual.replace('math.sqrt', '√'.replace('**', '^'))
            paso_legible = paso_legible.replace('--','+').replace('**','-')

            if paso_legible != pasos[-1]:
                pasos.append(paso_legible)

        except:
            break

    try:
        resultado_final = eval(expr_proc, {"__builtins__": {}}, {"math": math})
        if isinstance(resultado_final, float):
            resultado_final = round(resultado_final, 10)
            if resultado_final == int(resultado_final):
                resultado_final = int(resultado_final)
    except:
        resultado_final = "?"

    print(f"\n  {pasos[0]}")
    for paso in pasos[1:]:
        print(f"= {paso}")
    print(f"= {resultado_final} ✓")
    return resultado_final

def resolver_con_jerarquia(expresion_raw):
    try:
        expresion_raw = expresion_raw.split('=')[0]
        expr = preprocesar_expresion(expresion_raw)

        print(f"\nProcesando: : {expresion_raw}")
        resultado = mostrar_pasos(expresion_raw)

        return resultado, None
    
    except ZeroDivisionError:
        return None, "Division entre cero"
    except Exception as e:
        return None, str(e)
    
def procesar_imagen(ruta):
    img = Image.open(ruta)
    config = r'--oem 3 --psm 6'
    texto = pytesseract.image_to_string(img, config=config)

    lineas = [l.strip() for l in texto.split('\n') if l.strip()] 
    print (f"\nLineas detectadas: {lineas}\n")

    resultados = []
    for linea in lineas:
        resultado, error = resolver_con_jerarquia(linea)

        if isinstance(resultado, float):
            redondeado = round(resultado, 10)
            if redondeado == int(redondeado):
                resultado = int(redondeado)
            else:
                resultado = round(resultado, 4)

        if error:
            print(f"   {linea} → Error: {error}\n")
        else:
            print(f"   {linea} = {resultado}\n")
            resultados.append(f"{linea} = {resultado}")

    return resultados

if __name__ == "__main__":
    ruta = r"C:\Users\PC\Documents\codigos\extraerText\hola6.png"
    procesar_imagen(ruta)