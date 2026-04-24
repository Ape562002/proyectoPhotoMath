from pix2tex.cli import LatexOCR
from pytesseract import *
from PIL import Image
from sympy import *
from sympy.parsing.latex import parse_latex
import re, math
import cv2
import numpy as np

pytesseract.tesseract_cmd = r"C:\Users\PC\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
model = LatexOCR()

def tiene_simbolos_complejos(texto):
    patrones = [r'√', r'\^', r'V\d', r'\\', r'\d/\d']
    return any(re.search(p, texto) for p in patrones)

def reconocer_con_tesseract(ruta):
    img = Image.open(ruta)
    config = r'--oem 3 --psm 6'
    return pytesseract.image_to_string(img, config=config).strip()

def preprocesar_para_pix2tex(ruta):
    img = cv2.imread(ruta, 0)
    img = cv2.convertScaleAbs(img, alpha=1.5, beta=10)
    _, img = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)

    h, w = img.shape
    img = cv2.resize(img, (w*2, h*2), interpolation=cv2.INTER_CUBIC)

    cv2.imwrite("temp_pix2tex.png", img)
    return Image.open("temp_pix2tex.png")

def reconocer_con_pix2tex(ruta):
    img = preprocesar_para_pix2tex(ruta)
    latex = model(img)
    return latex

def preprocesar_expresion(texto):
    expr = texto.strip()
    expr = expr.replace(' ', '').replace('\n', '')
    expr = expr.replace('–', '-').replace('—', '-').replace('−', '-')

    expr = re.sub(r'[Vv](\d+)', r'math.sqrt(\1)', expr)   
    expr = re.sub(r'[Vv]\(', r'math.sqrt(', expr)          


    expr = re.sub(r'[^0-9+\-*/=.^√()\[\]{}×÷]', '', expr)
    expr = expr.replace('×', '*').replace('÷', '/')
    expr = re.sub(r'(\d)x(\d)', r'\1*\2', expr)
    expr = expr.replace('--', '+').replace('+-', '-')
    expr = expr.replace('-+', '-').replace('++', '+')
    expr = expr.replace('[', '(').replace(']', ')')
    expr = expr.replace('{', '(').replace('}', ')')
    expr = expr.replace('^', '**')
    expr = re.sub(r'√(\d+)', r'math.sqrt(\1)', expr)
    expr = re.sub(r'√\(', r'math.sqrt(', expr)
    expr = re.sub(r'(\d)\(', r'\1*(', expr)
    expr = re.sub(r'\)(\d)', r')*\1', expr)
    return expr

def resolver_latex_sympy(latex):
    try:
        expr = parse_latex(latex)
        variables = expr.free_symbols

        if not variables:
            resultado = float(expr.evalf())
            return int(resultado) if resultado == int(resultado) else resultado
        elif '=' in latex:
            soluciones = solve(expr, list(variables))
            return soluciones
        else:
            return {"simplificada": simplify(expr), "factorizada": factor(expr)}
    except Exception as e:
        print(f"Error Sympy     :{e}")
        return None
    
def resolver_numero(expresion_raw):
    try:
        expresion_raw = expresion_raw.split("=")[0]
        expr = preprocesar_expresion(expresion_raw)
        print(f"    python  :{expr}")
        resultado = eval(expr, {"__builtins__": {}}, {"math":math})
        return int(resultado) if isinstance(resultado, float) and resultado.is_integer() else resultado
    except Exception as e:
        return f"Error: {e}"
    
def procesar_imagen(ruta):
    print(f"\n{'='*50}")
    print(f"Imagen: {ruta}")
    print(f"{'='*50}")

    texto = reconocer_con_tesseract(ruta)
    print(f"Tesseract       : '{texto}'")

    if tiene_simbolos_complejos(texto) or not texto:
        print ("→ Usando pix2tex + SymPy")
        latex = reconocer_con_pix2tex(ruta)
        print(f"Latex       : {latex}")
        resultado = resolver_latex_sympy(latex)
    else:
        print("→ Usando Tesseract + eval")
        resultado = resolver_numero(texto)

    print(f"\nRESULTADO FINAL  : {resultado}")
    return resultado

if __name__ == "__main__":
    ruta = r"C:\Users\PC\Documents\codigos\extraerText\ecuaciones11.png"
    procesar_imagen(ruta)
