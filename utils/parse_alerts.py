import pymysql
import sys
import unicodedata
import os
import json
from bs4 import BeautifulSoup

# Example script of how you could parse Google Scholar HTML emails and ingest information into the database

def openDB():
    with open('/path/to/config.json', 'r') as cFile:
        cInfo = cFile.read()
    cVars = json.loads(cInfo)
    dbuser = str(cVars['dbuser'])
    dbpass = str(cVars['dbpass'])
    dbname = str(cVars['dbname'])
    dbhost = str(cVars['dbhost'])

    db = pymysql.connect(host=dbhost, user=dbuser, passwd=dbpass, db=dbname)
    cur = db.cursor()

    return (db, cur)


def closeDB(db):
    db.close()

    return


if __name__ == '__main__':
    filename = sys.argv[1]

    with open(filename) as f:
        rawContent = []
        for line in f:
            if '</style></head><body>' in line:
                rawContent.append(line.replace('</style></head><body>', '<html><head><title>email</title></head><body>'))

    i = 0 
    html = BeautifulSoup(rawContent[0], features='lxml')
    inEmail = 'false'
    db, cur = openDB()

    for link in html.find_all('a'):
        href = link.get('href')

        if '/scholar_url?url=' in href:
            title = link.get_text()
            title = unicodedata.normalize(
                    'NFKD', title).encode('ascii', 'ignore')
            other = html.html.body.div.find_all('div', style='color:#006621; line-height:18px')[i].text
            try:
                year = other.split('-')[1].split(',')[1].strip()
                year = unicodedata.normalize(
                    'NFKD', year).encode('ascii', 'ignore')
                year = year.decode()
            except IndexError:
                year = '0000'

            authors = other.split('-')[0]
            authors = unicodedata.normalize(
                'NFKD', authors).encode('ascii', 'ignore')
            authors = authors.decode().split('=')[0]

            try:
                journal = other.split('-')[1].split(',')[0].strip()
                journal = unicodedata.normalize(
                    'NFKD', journal).encode('ascii', 'ignore')
            except IndexError:
                journal = ''

            i += 1
            # CHECK PUBLICATIONS TABLE FOR MATCH BEFOREHAND
            sql = "SELECT COUNT(*) FROM publications WHERE title = %s"
            completed = 'true'
            decodedTitle = title.decode().replace("'", "\\'")
            try:
                cur.execute(sql, (decodedTitle))
                db.commit()
            except:
                db.rollback()
            count = cur.fetchall()[0][0]
            if(count == 0 or 'abstract' in journal.decode().lower() or jCheck == 0):
                if journal != '':
                    sql = "INSERT INTO newPublications (title, authors, journal, reviewStatus, link) VALUES (%s, %s, %s, %s, %s)"
                    decodedJournal = journal.decode().replace("'","\\'")
                    try:
                        cur.execute(sql, (decodedTitle, authors, decodedJournal, 'unassigned', href))
                        db.commit()
                        print("PUBLICATION ACCEPTED: " + title.decode())
                    except (pymysql.err.IntegrityError, pymysql.err.DataError) as e:
                        print("DUPLICATE OR BAD ENTRY: " + title.decode())
                else:
                    sql = "INSERT INTO newPublications (title, authors, journal, reviewStatus, link) VALUES (%s, %s, %s, %s, %s)"
                    try:
                        cur.execute(sql, (decodedTitle, authors, '--', 'unassigned', href))
                        db.commit()
                        print("PUBLICATION ACCEPTED: " + title.decode())
                    except (pymysql.err.IntegrityError, pymysql.err.DataError) as e:
                        print("DUPLICATE OR BAD ENTRY: " + title.decode())
            else:
                print("PUBLICATION REJECTED: " + title.decode() +
                      " already exists in publications table or is an abstract")
        if inEmail == 'true' and completed == 'true' and line == '\n':
            atTitle = 'true'
            completed = 'false'

    closeDB(db)
