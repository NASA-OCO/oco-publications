import pymysql
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def alertAssignments(db, cur):
    sql = 'SELECT COUNT(*) FROM newPublications WHERE reviewStatus="unassigned"'
    cur.execute(sql)
    results = cur.fetchone()
    unassigned = False
    if results[0] > 0:
        unassigned = results[0]

    sql = 'SELECT COUNT(*) FROM newPublications WHERE reviewStatus IN ("under_review","pending_upload")'
    cur.execute(sql)
    results = cur.fetchone()
    pending = False
    if results[0] > 0:
        pending = results[0]

    if unassigned or pending:
        server = smtplib.SMTP('localhost', 25)  
        server.ehlo()

        fromaddr = 'noreply@mail.com'
        toaddr = ['person-one@mail.com', 'person-two@mail.com']
        subject = 'New Publications Waiting for Review'

        msg = MIMEMultipart()
        msg['From'] = fromaddr
        msg['To'] = ', '.join(toaddr)
        msg['Subject'] = subject
        body = 'Hello,<br><br>'
        body = body + 'Current there are the following number of new publications waiting for assignment or review:<br>'
        if unassigned:
            body = body + '<b>-Unassigned New Publications:</b> %s<br>' % unassigned
        if pending:
            body = body + '<b>-New Publications Waiting for Review or Upload:</b> %s<br><br>' % pending
        body = body + 'Please go to <a href="https://link-to-your-site.com">https://link-to-your-site.com</a> to view more information about these new publications.<br><br>'
        msg.attach(MIMEText(body, 'html'))
        text = msg.as_string()
        try:
            server.sendmail(fromaddr, toaddr, text)
            server.close
            print('Message sent')
        except:
            print('Message failed to send.')

    return


def highlightAssignments(db, cur):
    sql = 'SELECT COUNT(*) FROM highlights WHERE instance IS NULL'
    cur.execute(sql)
    results = cur.fetchone()
    unassigned = False
    if results[0] > 0:
        unassigned = results[0]

    if unassigned:
        server = smtplib.SMTP('localhost', 25)
        server.ehlo()

        fromaddr = 'noreply@mail.com'
        toaddr = ['person-one@mail.com', 'person-two@mail.com']
        subject = 'New Publication Highlights Waiting for Assignment'

        msg = MIMEMultipart()
        msg['From'] = fromaddr
        msg['To'] = ', '.join(toaddr)
        msg['Subject'] = subject
        body = 'Hello,<br><br>'
        body = body + 'Current there are the following number of new publication highlights waiting for assignment:<br>'
        if unassigned:
            body = body + '- <b>Unassigned Highlights:</b> %s<br>' % unassigned
        body = body + 'Please go to <a href="https://link-to-your-site.com">https://link-to-your-site.com</a> to view more information about these new publications.<br><br>'
        msg.attach(MIMEText(body, 'html'))
        text = msg.as_string()
        try:
            server.sendmail(fromaddr, toaddr, text)
            server.close
            print('Message sent')
        except:
            print('Message failed to send.')

    return


def openDB():
    db = pymysql.connect(host="localhost",
                         user=os.getenv('MYSQLUSERNAME'),
                         passwd=os.getenv('MYSQLPASSWORD'),
                         db="oco2cite")

    cur = db.cursor()

    return (db, cur)


def closeDB(db):
    db.close()

    return


if __name__ == '__main__':
    db, cur = openDB()
    alertAssignments(db, cur)
    highlightAssignments(db, cur)

    closeDB(db)
