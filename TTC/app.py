from flask import Flask
from flask import render_template, request, redirect, url_for
import requests
import json
from urllib.request import urlopen

app = Flask(__name__)
app.secret_key = b'gwgnwgwgw45646'


def get_results(kolo,tym):

    if tym == "A":
        tym = "6029"

    elif tym == "B":
        tym = "6030"

    elif tym == "C":
        tym = "6031"

    elif tym == "D":
        tym = "6330"
    
    elif tym == "E":
        tym = "6331"
    
    elif tym == "zeny":
        tym = "6127"

    session = requests.Session()

    main_url = "https://stis.ping-pong.cz/tabulka/svaz-420103/rocnik-2025/soutez-6030"
    api_url  = "https://stis.ping-pong.cz/api/?q=tabulka/svaz-420103/rocnik-2025/soutez-6030/format.json"

    main_url = f"https://stis.ping-pong.cz/tabulka/svaz-420103/rocnik-2025/soutez-{tym}"
    api_url  = f"https://stis.ping-pong.cz/api/?q=tabulka/svaz-420103/rocnik-2025/soutez-{tym}/format.json"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Referer": main_url
    }

    # Step 1: visit main page to get cookies
    session.get(main_url, headers=headers)

    # Step 2: POST to API
    payload = {
        "action": "load",
        "typ": "utkani",
        "key": "evall",
        "id": tym,
        "kolo": kolo
    }

    r = session.post(api_url, data=payload, headers=headers)
    
   # print(r.status_code)
    #print(r.headers.get('Content-Type'))
    #print(r.text)  # see what actually came back

    data = r.json()



    for k in range(len(data["utkani"])):
        
        for key, value in data["utkani"][k].items():
            if value == "60642" or value == "60643" or value == "62653" or value == "62654" or value == "60892": #60641 = A ,60642 =B , 60643 = C, 62653 = D, 62654 = E, 60892 = zeny
                #for key, value in data["utkani"][k].items():
                    #print(f"{key}:{value}")

                datum = data["utkani"][k]["dtum"]
                nazev_domaci = data["utkani"][k]["nazev_domaci"]
                nazev_hoste = data["utkani"][k]["nazev_hoste"]
                poznamka = data["utkani"][k]["poznamka"]
                if poznamka == None:
                    #print("Kolo neodehráno")
                    return 1
                poznamka_data = poznamka.split(",")
                #print(poznamka_data)
                for item in poznamka_data:
                    item.strip()
                
                
                vysledek = poznamka_data[0]
                index = vysledek.find(" ")
                vysledek = vysledek[index+1:]
                
                sety = poznamka_data[1]
                index = sety.strip().find(" ")
                sety = sety[-index:]
                
                body_ctyrhra = poznamka_data[2]
                index = body_ctyrhra.strip().find(" ")
                body_ctyrhra = body_ctyrhra[-index+1:].strip()           

                body_domaci=[]
                body_hostu = []
                k = 2

                search_hoste = "body hostů"
                search_domaci = "body domácích"
                for i in range(len(poznamka_data)):
                    
                    if search_hoste in str(poznamka_data[i]).lower():
                        index_body_hostu = i
                    elif search_domaci in str(poznamka_data[i]).lower():
                        index_body_domaci = i
                    else:  continue
                body_hostu.append(poznamka_data[index_body_hostu:])
                body_domaci.append(poznamka_data[index_body_domaci:index_body_hostu])
                #while k != 6:
                #    k = k + 1
                #    body_domaci.append(poznamka_data[k])
                #    try:
                #        body_hostu.append(poznamka_data[k+4])
                #    except:
                #        body_hostu.append(poznamka_data[k+3])


                return [nazev_domaci,nazev_hoste,vysledek,sety,body_ctyrhra,body_domaci,body_hostu,datum]
        
            elif value=="60641":
                #for key, value in data["utkani"][k].items():
                    #print(f"{key}:{value}")

                datum = data["utkani"][k]["dtum"]
                nazev_domaci = data["utkani"][k]["nazev_domaci"]
                nazev_hoste = data["utkani"][k]["nazev_hoste"]
                poznamka = data["utkani"][k]["poznamka"]
                vysledek = data["utkani"][k]["vysledek"]
                #print("vysledek je:", vysledek) #doupravit
                if len(vysledek) >= 3 and int(vysledek) <200:
                    vysledek = vysledek[:1] + ":" + vysledek[2:]
                elif len(vysledek) == 3 and int(vysledek) > 200:
                    vysledek = vysledek[0] + ":" + vysledek[1:]
                elif len(vysledek) > 3:
                    vysledek = vysledek[:2] + ":" + vysledek[3:]

                #print("vysledek je:", vysledek) #doupravit
                if poznamka == None:
                    #print("Kolo neodehráno")
                    return 1
                poznamka_data = poznamka.split(",")
                for item in poznamka_data:
                    item.strip()
                #print("Poznamka data:",poznamka_data)
                body_ctyrhra = poznamka_data[0]
                index = body_ctyrhra.find(" ")
                body_ctyrhra = body_ctyrhra[index+1:]

           
                body_domaci=[]
                body_hostu = []
                k = 2
                search_hoste = "body hostů"
                search_domaci = "body domácích"
                for i in range(len(poznamka_data)):
                    
                    if search_hoste in str(poznamka_data[i]).lower():
                        index_body_hostu = i
                    elif search_domaci in str(poznamka_data[i]).lower():
                        index_body_domaci = i
                    else:  continue
                body_hostu.append(poznamka_data[index_body_hostu:])
                body_domaci.append(poznamka_data[index_body_domaci:index_body_hostu])
                sety=0
                    
 
                    
                return [nazev_domaci,nazev_hoste,vysledek,sety,body_ctyrhra,body_domaci,body_hostu,datum]

    return 2

def structure_results(tym):
    
    kolo = 1
    result = 0
    vysledky = []
    nazvy_domaci = []
    nazvy_hoste = []
    sety=[]
    body_domacich = []
    body_hostu = []
    body_ctyrhry = []
    datumy = []

    counter = 0
    while True:
        
        #print(kolo)
        result = get_results(kolo,tym)


        if result == 1 or result == 2:
            counter = counter +1
            if counter == 3:
                break
            else :
                kolo = kolo + 1
                continue
        #print("REsult",result)
        nazvy_domaci.append(result[0])
        nazvy_hoste.append(result[1])
        vysledky.append(result[2])
        sety.append(result[3])
        body_ctyrhry.append(result[4])
        body_domacich.append(str(result[5]).replace("[","").replace("]","").replace("'",""))
        body_hostu.append(str(result[6]).replace("[","").replace("]","").replace("'",""))
        datumy.append(result[7])

        kolo = kolo + 1

        data = zip(nazvy_domaci,nazvy_hoste,vysledky,datumy,body_domacich,body_hostu)
    return data


@app.route("/",methods=["GET"])
def index():
    dataA = structure_results("A")
    dataB = structure_results("B")
    dataC = structure_results("C")
    data_zeny = structure_results("zeny")
    dataD = structure_results("D")
    dataE = structure_results("E")

        
    
    return render_template("index.html",dataA = dataA, dataC = dataC, dataB = dataB, data_zeny = data_zeny, dataD = dataD,dataE = dataE)

@app.route("/treninky",methods=["GET"])
def treninky():
    return render_template("treninky.html")

@app.route("/prispevky",methods=["GET"])
def prispevky():
    return render_template("prispevky.html")

@app.route("/tymy",methods=["GET"])
def tymy():
    tymy = {
        "Zeny": [
            {"name":"Hudečková Hana","birth_year":"1987"},
            {"name":"Zatřepálková Lenka","birth_year":"1968"},
            {"name":"Makarová Tereza","birth_year":"2006"},
            {"name":"Kůsová Adéla","birth_year":"2007"},
            {"name":"Baštová Zuzana","birth_year":"2011"},
            {"name":"Tomsová Kateřina","birth_year":"1972"}
        ],

        "A Tym": [
            {"name":"Šějvl Jakub","birth_year":"2000"},
            {"name":"Zatřepálek Petr","birth_year":"1995"},
            {"name":"Papírník Pavel","birth_year":"1971"},
            {"name":"Strnad Richard","birth_year":"1997"},
            {"name":"Sysel Vojtěch","birth_year":"2000"},
            {"name":"Šubrt Jaroslav","birth_year":"1976"},
            {"name":"Zatřepálek Pavel","birth_year":"1968"},
            {"name":"Graf Miloš","birth_year":"1972"},
            {"name":"Mifka Alexius","birth_year":"1962"},
            {"name":"Muhlfeit Luboš","birth_year":"1975"},
            {"name":"Hendrych Ladislav","birth_year":"1983"},
            {"name":"Ivan Milan","birth_year":"1964"},
            {"name":"Jablončík Tomáš","birth_year":"2008"}
        ],
        "B Tým":[
    
            {"name":"Sysel Vojtěch","birth_year":"2000"},
            {"name":"Šubrt Jaroslav","birth_year":"1976"},
            {"name":"Zatřepálek Pavel","birth_year":"1968"},
            {"name":"Graf Miloš","birth_year":"1972"},
            {"name":"Mifka Alexius","birth_year":"1962"},
            {"name":"Muhlfeit Luboš","birth_year":"1975"},
            {"name":"Hendrych Ladislav","birth_year":"1983"},
            {"name":"Ivan Milan","birth_year":"1964"},
            {"name":"Vošahlík Radek","birth_year":"1976"},
            {"name":"Svoboda Milan st.","birth_year":"1975"},
            {"name":"Semián Richard","birth_year":"1973"},
            {"name":"Sysel Pavel","birth_year":"1964"}
            
        ],
    
    "C Tým": [
        
            {"name":"Mifka Alexius","birth_year":"1962"},
            {"name":"Muhlfeit Luboš","birth_year":"1975"},
            {"name":"Hendrych Ladislav","birth_year":"1983"},
            {"name":"Ivan Milan","birth_year":"1964"},
            {"name":"Zatřepálková Lenka","birth_year":"1968"},
            {"name":"Vošahlík Radek","birth_year":"1976"},
            {"name":"Svoboda Milan st.","birth_year":"1975"},
            {"name":"Nekola Tomáš st","birth_year":"1973"},
            {"name":"Semián Richard","birth_year":"1973"},
            {"name":"Lang Petr","birth_year":"1971"},
            {"name":"Hliněnský Martin","birth_year":"2005"},
            {"name":"Bessenyey","birth_year":"1963"},
            {"name":"Baštecký Jan","birth_year":"2006"},
            {"name":"Jeník Tadeáš","birth_year":"2008"},
            {"name":"Baštová Zuzana","birth_year":"2011"},
            {"name":"Přenosil Lukáš","birth_year":"2013"},
            {"name":"Mráz Jáchym","birth_year":"2015"},
            {"name":"Balák Kryštof","birth_year":"2001"},
            {"name":"Pokorná Bára","birth_year":"2003"},
    ]
    


    }

    return render_template("tymy.html",tymy=tymy)

@app.route("/kontakt", methods=["GET"])
def kontakt():
    return render_template("kontakt.html")


