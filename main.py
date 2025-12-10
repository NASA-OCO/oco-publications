import bottle_mysql
import datetime
import os
import json
import smtplib
import csv
from bottle import Bottle, run, route, redirect, template, static_file, request, response, post, get, put, HTTPError
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

with open('../config.json', 'r') as cFile:
    cInfo = cFile.read()
cVars = json.loads(cInfo)
dbuser = str(cVars['dbuser'])
dbpass = str(cVars['dbpass'])
dbname = str(cVars['dbname'])
dbhost = str(cVars['dbhost'])
webhost = str(cVars['webhost'])
webport = cVars['webport']
certFile = str(cVars['certFile'])
keyFile = str(cVars['keyFile'])

app = Bottle()
plugin = bottle_mysql.Plugin(
    dbuser=dbuser, dbpass=dbpass, dbname=dbname, dbhost=dbhost)
app.install(plugin)


# Static files
@app.route('/css/<filename:re:.*\.css>')
def server_static(filename):
    return static_file(filename, root='site/css')


@app.route('/js/<filename:re:.*\.js>')
def server_static(filename):
    return static_file(filename, root='site/js')


@app.route('/images/<filename:re:.*\.jpg>')
def server_static(filename):
    return static_file(filename, root='images')


@app.route('/images/<filename:re:.*\.png>')
def server_static(filename):
    return static_file(filename, root='site/images')


@app.route('/images/icons/<filename:re:.*\.png>')
def server_static(filename):
    return static_file(filename, root='site/images/icons')


@app.route('/fonts/Roboto/<filename:re:.*\.ttf>')
def server_static(filename):
    return static_file(filename, root='site/fonts/Roboto')


@app.route('/fonts/Roboto_Condensed/<filename:re:.*\.ttf>')
def server_static(filename):
    return static_file(filename, root='site/fonts/Roboto_Condensed')


@app.route('/slides/<filename>')
def server_static(filename):
    return static_file(filename, root='slides')


# Home page
@app.route('/')
def index(db):
    db.execute('SELECT DISTINCT year FROM publications p, statuses s WHERE p.sID=s.sID AND s.sID=1 AND p.reviewed=1 ORDER BY year DESC')
    years = list(db.fetchall())
    info = {}
    db.execute('SELECT p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID IN (3,4) AND p.reviewed=1 ORDER BY a.lastName, p.title ASC')
    if db.rowcount > 0:
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info['Papers submitted and currently in review'] = row
    for thisYear in years:
        db.execute(
            'SELECT p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID=1 AND p.reviewed=1 AND p.year="%s" ORDER BY a.lastName, p.title ASC', (thisYear['year'],))
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info[thisYear['year']] = row
    db.execute('SELECT title FROM publications WHERE reviewed=1')
    numOfPubs = db.rowcount
    years.append({'year': 'in press / in review'})
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'

    return template('site/index.html', menuFile=menuFile, footerFile=footerFile, info=info, numOfPubs=numOfPubs, filterYear=False, years=years)


@app.route('/', method='POST')
def filter_index(db):
    filterYear = request.forms.getall('filterYear')
    db.execute('SELECT DISTINCT year FROM publications p, statuses s WHERE p.sID=s.sID AND s.sID=1 AND p.reviewed=1 ORDER BY year DESC')
    years = list(db.fetchall())
    info = {}
    if filterYear[0] == 'all':
        redirect('/')
    if filterYear[0] == 'in press / in review':
        db.execute('SELECT p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID IN (3,4) AND p.reviewed=1 ORDER BY a.lastName, p.title ASC')
        if db.rowcount > 0:
            row = list(db.fetchall())
            for index, thisRow in enumerate(row):
                getAuthorArray = json.loads(thisRow['fullAuthorIds'])
                authorList = ''
                for thisAuthorID in getAuthorArray:
                    db.execute(
                        'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                    aRow = db.fetchall()
                    if thisAuthorID == getAuthorArray[0]:
                        name = '%s, %s.' % (
                            aRow[0]['lastName'], aRow[0]['firstInitial'])
                        if aRow[0]['middleInitial'] != None:
                            name += '%s., ' % aRow[0]['middleInitial']
                        else:
                            name += ', '
                    else:
                        name = '%s. ' % aRow[0]['firstInitial']
                        if aRow[0]['middleInitial'] != None:
                            name += '%s. ' % aRow[0]['middleInitial']
                        name += '%s, ' % aRow[0]['lastName']
                    if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                        authorList += 'and %s' % name
                    else:
                        authorList += name
                authorList = authorList[0:-2]
                thisRow['authors'] = authorList
                row[index] = thisRow
            info['Papers submitted and currently in review'] = row
    else:
        thisYear = {'year': filterYear}
        db.execute(
            'SELECT p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID=1 AND p.reviewed=1 AND p.year=%s ORDER BY a.lastName, p.title ASC', (thisYear['year'][0],))
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info[thisYear['year'][0]] = row
    db.execute(
        'SELECT title FROM publications WHERE reviewed=1')
    numOfPubs = db.rowcount
    years.append({'year': 'in press / in review'})
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/index.html', menuFile=menuFile, footerFile=footerFile, info=info, numOfPubs=numOfPubs, years=years, filterYear=filterYear)

# Add Publication Form


@app.route('/add')
def add_publication(db):
    db.execute('SELECT jName, jID FROM journals ORDER BY jName ASC')
    row = db.fetchall()
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/add.html', menuFile=menuFile, footerFile=footerFile, row=row, assignInfo=False)


@app.route('/add/<nID>', method='GET')
def add_publication_from_assign(db, nID):
    db.execute(
        'SELECT title, authors, journal FROM newPublications WHERE nID=%s', (nID,))
    assignInfo = db.fetchone()
    db.execute('SELECT jName, jID FROM journals ORDER BY jName ASC')
    row = db.fetchall()
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/add.html', menuFile=menuFile, footerFile=footerFile, row=row, assignInfo=assignInfo)


@app.route('/add', method='POST')
def do_add_publication(db):
    status = request.forms.getall('status')
    authors = request.forms.getunicode('authors')
    title = request.forms.getunicode('title')
    journal1 = request.forms.getunicode('journal1')
    journal2 = request.forms.getunicode('journal2')
    volume = request.forms.get('volume')
    number = request.forms.get('number')
    pages = request.forms.get('pages')
    doi = request.forms.get('doi')
    year = request.forms.get('year')
    instrument = request.forms.getall('instrument')
    products = request.forms.getall('products')
    topics = request.forms.getall('topics')
    country = request.forms.get('country')
    authorIDs = []
    authorList = authors.split(',')
    duplicate = False
    db.execute('SELECT pID FROM publications WHERE LOWER(title)="%s"',
               (title.lower(),))
    if db.rowcount > 0:
        duplicate = True
    db.execute('SELECT doi FROM publications WHERE lower(doi)= "%s"',
               (doi.lower(),))
    if db.rowcount > 0:
        duplicate = True
    if duplicate == True:
        message = 'You are trying to submit a pulbication that is already in the database.  Please check the publication list -- if you are unable to find an existing publication with this title or DOI, please contact the webmaster.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/add-confirm.html', menuFile=menuFile, footerFile=footerFile, message=message)
    for thisAuthor in authorList:
        thisAuthor = thisAuthor.strip()
        initials = thisAuthor.split(' ')[0]
        firstInitial = initials.split('.')[0]
        if '-' in initials:
            firstInitial += '.-%s' % initials[3]
            try:
                middleInitial = initials[5]
            except (KeyError, IndexError) as e:
                middleInitial = None
        else:
            try:
                middleInitial = initials.split('.')[1]
            except IndexError:
                middleInitial = None
        lastName = " ".join(thisAuthor.split(' ')[1:])
        if middleInitial != None and middleInitial != '':
            db.execute('SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s AND middleInitial=%s',
                       (lastName, firstInitial, middleInitial,))
        else:
            db.execute(
                'SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s', (lastName, firstInitial,))
        if db.rowcount > 0:
            aID = db.fetchone()
        else:
            if middleInitial != None and middleInitial != '':
                db.execute('INSERT INTO authors SET lastName=%s, firstInitial=%s, middleInitial=%s',
                           (lastName, firstInitial, middleInitial))
            else:
                db.execute(
                    'INSERT INTO authors SET lastName=%s, firstInitial=%s', (lastName, firstInitial,))
            if middleInitial != None and middleInitial != '':
                db.execute('SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s AND middleInitial=%s',
                           (lastName, firstInitial, middleInitial,))
            else:
                db.execute(
                    'SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s', (lastName, firstInitial,))
            aID = db.fetchone()
        authorIDs.append(aID['aID'])
    aID = authorIDs[0]
    iID = instrument[0]
    sID = status[0]
    if journal1:
        jID = journal1
    if journal2:
        db.execute('INSERT INTO journals SET jName=%s', (journal2,))
        db.execute('SELECT jID FROM journals WHERE jName=%s', (journal2,))
        jID = db.fetchone()
        jID = jID['jID']
    if not volume:
        volume = None
    if not number:
        number = None
    if not pages:
        pages = None
    if not doi:
        doi = None
    if not country:
        country = None
    if products:
        if 'L1 Radiance' in products:
            product_l1Radiance = 1
        else: 
            product_l1Radiance = 0
        if 'L2 XCO2' in products:
            product_l2Xco2 = 1
        else:
            product_l2Xco2 = 0
        if 'L2 SIF' in products:
            product_l2SIF = 1
        else:
            product_l2SIF = 0
        if 'L3 XCO2' in products:
            product_l3Xco2 = 1
        else:
            product_l3Xco2 = 0
        if 'L3 SIF' in products:
            product_l3Sif = 1
        else:
            product_l3Sif = 0
        if 'L4 Flux' in products:
            product_l4Flux = 1
        else:
            product_l4Flux = 0
        if 'Other' in products:
            product_other = 1
        else:
            product_other = 0
    else:
        product_l1Radiance = 0
        product_l2Xco2 = 0
        product_l2SIF = 0
        product_l3Xco2 = 0
        product_l3Sif = 0
        product_l4Flux = 0
        product_other = 0
    if topics:
        if 'Calibration' in topics:
            topic_calibration = 1
        else:
            topic_calibration = 0
        if 'ABSCO' in topics:
            topic_absco = 1
        else:
            topic_absco = 0
        if 'Retrieval Algorithm' in topics:
            topic_retrievalAlgorithm = 1
        else:
            topic_retrievalAlgorithm = 0
        if 'Validation' in topics:
            topic_validation = 1
        else:
            topic_validation = 0
        if 'Uncertainty' in topics:
            topic_uncertainty = 1
        else:
            topic_uncertainty = 0
        if 'Urban / Local' in topics:
            topic_urbanLocal = 1
        else:
            topic_urbanLocal = 0
        if 'Atmospheric Inversion' in topics:
            topic_atmosphericInversion = 1
        else:
            topic_atmosphericInversion = 0
        if 'Carbon / Climate Interactions' in topics:
            topic_carbonClimateInteractions = 1
        else:
            topic_carbonClimateInteractions = 0
        if 'Carbon / Water Interactions' in topics:
            topic_carbonWaterInteractions = 1
        else:
            topic_carbonWaterInteractions = 0
        if 'Societal Impacts' in topics:
            topic_societalImpacts = 1
        else: 
            topic_societalImpacts = 0
        if 'Other' in topics:
            topic_other = 1
        else:
            topic_other = 0
    else:
        topic_calibration = 0
        topic_absco = 0
        topic_retrievalAlgorithm = 0
        topic_validation = 0
        topic_uncertainty = 0
        topic_urbanLocal = 0
        topic_atmosphericInversion = 0
        topic_carbonClimateInteractions = 0
        topic_carbonWaterInteractions = 0
        topic_societalImpacts = 0
        topic_other = 0
    authorString = ''
    for thisAuthorID in authorIDs:
        db.execute(
            'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
        aRow = db.fetchall()
        if thisAuthorID == authorIDs[0]:
            name = '%s, %s.' % (
                aRow[0]['lastName'], aRow[0]['firstInitial'])
            if aRow[0]['middleInitial'] != None:
                name += '%s., ' % aRow[0]['middleInitial']
            else:
                name += ', '
        else:
            name = '%s. ' % aRow[0]['firstInitial']
            if aRow[0]['middleInitial'] != None:
                name += '%s. ' % aRow[0]['middleInitial']
            name += '%s, ' % aRow[0]['lastName']
        if thisAuthorID == authorIDs[-1] and len(authorIDs) > 1:
            authorString += 'and %s' % name
        else:
            authorString += name
    authorString = authorString[0:-2]
    db.execute('INSERT INTO publications SET sID=%s, fullAuthorIDs=%s, title=%s, year=%s, iID=%s, aID=%s, jID=%s, volume=%s, number=%s, pages=%s, doi=%s, authorString=%s, product_l1Radiance=%s, product_l2Xco2=%s, product_l2SIF=%s, product_l3Xco2=%s, product_l3Sif=%s, product_l4Flux=%s, product_other=%s, topic_calibration=%s, topic_absco=%s, topic_retrievalAlgorithm=%s, topic_validation=%s, topic_uncertainty=%s, topic_urbanLocal=%s, topic_atmosphericInversion=%s, topic_carbonClimateInteractions=%s, topic_carbonWaterInteractions=%s, topic_societalImpacts=%s, topic_other=%s, country=%s, reviewed=1',
               (sID, str(authorIDs), title, year, iID, aID, jID, volume, number, pages, doi, authorString, product_l1Radiance, product_l2Xco2, product_l2SIF, product_l3Xco2, product_l3Sif, product_l4Flux, product_other, topic_calibration, topic_absco, topic_retrievalAlgorithm, topic_validation, topic_uncertainty, topic_urbanLocal, topic_atmosphericInversion, topic_carbonClimateInteractions, topic_carbonWaterInteractions, topic_societalImpacts,  topic_other, country,))
    db.execute('SELECT pID FROM publications WHERE doi=%s',
               (doi,))
    newInfo = db.fetchone()
    db.execute('INSERT INTO highlights SET pID=%s', (newInfo['pID'],))
    message = 'Thank you for submitting the publication.'
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/add-confirm.html', menuFile=menuFile, footerFile=footerFile, message=message)


# Update List


@app.route('/update-list')
def update_list(db):
    db.execute('SELECT DISTINCT year FROM publications p, statuses s WHERE p.sID=s.sID AND s.sID=1 AND p.reviewed=1 ORDER BY year DESC')
    years = list(db.fetchall())
    info = {}
    db.execute('SELECT p.pID, p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID IN (3,4) AND p.reviewed=1 ORDER BY a.lastName, p.title ASC')
    if db.rowcount > 0:
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info['Papers submitted and currently in review'] = row
    for thisYear in years:
        db.execute(
            'SELECT p.pID, p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID=1 AND p.reviewed=1 AND p.year="%s" ORDER BY a.lastName, p.title ASC', (thisYear['year'],))
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info[thisYear['year']] = row
    years.append({'year': 'in press / in review'})
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/update-list.html', menuFile=menuFile, footerFile=footerFile, info=info, filterYear=False, years=years)


@app.route('/update-list', method='POST')
def filter_update_list(db):
    filterYear = request.forms.getall('filterYear')
    db.execute('SELECT DISTINCT year FROM publications p, statuses s WHERE p.sID=s.sID AND s.sID=1 AND p.reviewed=1 ORDER BY year DESC')
    years = list(db.fetchall())
    info = {}
    if filterYear[0] == 'all':
        redirect('/update-list')
    if filterYear[0] == 'in press / in review':
        db.execute('SELECT p.pID, p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID IN (3,4) AND p.reviewed=1 ORDER BY a.lastName, p.title ASC')
        if db.rowcount > 0:
            row = list(db.fetchall())
            for index, thisRow in enumerate(row):
                getAuthorArray = json.loads(thisRow['fullAuthorIds'])
                authorList = ''
                for thisAuthorID in getAuthorArray:
                    db.execute(
                        'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                    aRow = db.fetchall()
                    if thisAuthorID == getAuthorArray[0]:
                        name = '%s, %s.' % (
                            aRow[0]['lastName'], aRow[0]['firstInitial'])
                        if aRow[0]['middleInitial'] != None:
                            name += '%s., ' % aRow[0]['middleInitial']
                        else:
                            name += ', '
                    else:
                        name = '%s. ' % aRow[0]['firstInitial']
                        if aRow[0]['middleInitial'] != None:
                            name += '%s. ' % aRow[0]['middleInitial']
                        name += '%s, ' % aRow[0]['lastName']
                    if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                        authorList += 'and %s' % name
                    else:
                        authorList += name
                authorList = authorList[0:-2]
                thisRow['authors'] = authorList
                row[index] = thisRow
            info['Papers submitted and currently in review'] = row
    else:
        thisYear = {'year': filterYear}
        db.execute(
            'SELECT p.pID, p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription FROM publications p, journals j, statuses s, authors a WHERE p.jID=j.jID AND p.sID=s.sID AND a.aID=p.aID AND s.sID=1 AND p.reviewed=1 AND p.year=%s ORDER BY a.lastName, p.title ASC', (thisYear['year'][0],))
        row = list(db.fetchall())
        for index, thisRow in enumerate(row):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            row[index] = thisRow
        info[thisYear['year'][0]] = row
    years.append({'year': 'in press / in review'})
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/update-list.html', menuFile=menuFile, footerFile=footerFile, info=info, filterYear=filterYear, years=years)

# Update Publication Form


@app.route('/update/<pID>')
def update_publication(db, pID):
    db.execute('SELECT jName, jID FROM journals ORDER BY jName ASC')
    jRow = db.fetchall()
    db.execute('SELECT p.pID, p.title, p.year, p.doi, p.volume, p.number, p.pages, p.fullAuthorIds, j.jName, s.statusDescription, s.sID, i.iID, p.product_l1Radiance, p.product_l2Xco2, p.product_l2Sif, p.product_l3Xco2, p.product_l3Sif, p.product_l4Flux, p.product_other, p.topic_calibration, p.topic_absco, p.topic_retrievalAlgorithm, p.topic_validation, p.topic_uncertainty, p.topic_urbanLocal, p.topic_atmosphericInversion, p.topic_carbonClimateInteractions, p.topic_carbonWaterInteractions, p.topic_societalImpacts,  p.topic_other, p.country FROM publications p, journals j, statuses s, authors a, instruments i WHERE p.jID=j.jID AND p.iID=i.iID AND p.sID=s.sID AND a.aID=p.aID AND p.pID=%s', (pID,))
    pRow = db.fetchone()
    getAuthorArray = json.loads(pRow['fullAuthorIds'])
    authorList = ''
    for thisAuthorID in getAuthorArray:
        db.execute(
            'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
        aRow = db.fetchall()
        name = '%s.' % aRow[0]['firstInitial']
        if aRow[0]['middleInitial'] != None:
            name += '%s.' % aRow[0]['middleInitial']
        name += ' %s, ' % aRow[0]['lastName']
        authorList += name
    authorList = authorList[0:-2]
    pRow['authors'] = authorList
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/update.html', menuFile=menuFile, footerFile=footerFile, jRow=jRow, pRow=pRow)


@app.route('/update', method='POST')
def do_update_publication(db):
    pID = request.forms.get('pID')
    status = request.forms.getall('status')
    authors = request.forms.getunicode('authors')
    title = request.forms.getunicode('title')
    journal1 = request.forms.getunicode('journal1')
    journal2 = request.forms.getunicode('journal2')
    volume = request.forms.get('volume')
    number = request.forms.get('number')
    pages = request.forms.get('pages')
    doi = request.forms.get('doi')
    year = request.forms.get('year')
    instrument = request.forms.getall('instrument')
    products = request.forms.getall('products')
    topics = request.forms.getall('topics')
    country = request.forms.get('country')
    authorIDs = []
    authorList = authors.split(',')
    for thisAuthor in authorList:
        thisAuthor = thisAuthor.strip()
        initials = thisAuthor.split(' ')[0]
        firstInitial = initials.split('.')[0]
        if '-' in initials:
            firstInitial += '.-%s' % initials[3]
            try:
                middleInitial = initials[5]
            except (KeyError, IndexError) as e:
                middleInitial = None
        else:
            try:
                middleInitial = initials.split('.')[1]
            except IndexError:
                middleInitial = None
        lastName = " ".join(thisAuthor.split(' ')[1:])
        if middleInitial != None and middleInitial != '':
            db.execute('SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s AND middleInitial=%s',
                       (lastName, firstInitial, middleInitial, ))
        else:
            db.execute(
                'SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s AND middleInitial IS NULL', (lastName, firstInitial,))
        if db.rowcount > 0:
            aID = db.fetchone()
        else:
            if middleInitial != None and middleInitial != '':
                db.execute('INSERT INTO authors SET lastName=%s, firstInitial=%s, middleInitial=%s',
                           (lastName, firstInitial, middleInitial,))
            else:
                db.execute(
                    'INSERT INTO authors SET lastName=%s, firstInitial=%s', (lastName, firstInitial,))
            if middleInitial != None and middleInitial != '':
                db.execute('SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s AND middleInitial=%s',
                           (lastName, firstInitial, middleInitial,))
            else:
                db.execute(
                    'SELECT aID FROM authors WHERE lastName=%s AND firstInitial=%s', (lastName, firstInitial,))
            aID = db.fetchone()
        authorIDs.append(aID['aID'])
    aID = authorIDs[0]
    iID = instrument[0]
    sID = status[0]
    if journal1:
        jID = journal1
    if journal2:
        db.execute('INSERT INTO journals SET jName=%s', (journal2,))
        db.execute('SELECT jID FROM journals WHERE jName=%s', (journal2,))
        jID = db.fetchone()
        jID = jID['jID']
    if not volume:
        volume = None
    if not number:
        number = None
    if not pages:
        pages = None
    if not doi:
        doi = None
    if not country:
        country = None
    if products:
        if 'L1 Radiance' in products:
            product_l1Radiance = 1
        else: 
            product_l1Radiance = 0
        if 'L2 XCO2' in products:
            product_l2Xco2 = 1
        else:
            product_l2Xco2 = 0
        if 'L2 SIF' in products:
            product_l2SIF = 1
        else:
            product_l2SIF = 0
        if 'L3 XCO2' in products:
            product_l3Xco2 = 1
        else:
            product_l3Xco2 = 0
        if 'L3 SIF' in products:
            product_l3Sif = 1
        else:
            product_l3Sif = 0
        if 'L4 Flux' in products:
            product_l4Flux = 1
        else:
            product_l4Flux = 0
        if 'Other' in products:
            product_other = 1
        else:
            product_other = 0
    else:
        product_l1Radiance = 0
        product_l2Xco2 = 0
        product_l2SIF = 0
        product_l3Xco2 = 0
        product_l3Sif = 0
        product_l4Flux = 0
        product_other = 0
    if topics:
        if 'Calibration' in topics:
            topic_calibration = 1
        else:
            topic_calibration = 0
        if 'ABSCO' in topics:
            topic_absco = 1
        else:
            topic_absco = 0
        if 'Retrieval Algorithm' in topics:
            topic_retrievalAlgorithm = 1
        else:
            topic_retrievalAlgorithm = 0
        if 'Validation' in topics:
            topic_validation = 1
        else:
            topic_validation = 0
        if 'Uncertainty' in topics:
            topic_uncertainty = 1
        else:
            topic_uncertainty = 0
        if 'Urban / Local' in topics:
            topic_urbanLocal = 1
        else:
            topic_urbanLocal = 0
        if 'Atmospheric Inversion' in topics:
            topic_atmosphericInversion = 1
        else:
            topic_atmosphericInversion = 0
        if 'Carbon / Climate Interactions' in topics:
            topic_carbonClimateInteractions = 1
        else:
            topic_carbonClimateInteractions = 0
        if 'Carbon / Water Interactions' in topics:
            topic_carbonWaterInteractions = 1
        else:
            topic_carbonWaterInteractions = 0
        if 'Societal Impacts' in topics:
            topic_societalImpacts = 1
        else: 
            topic_societalImpacts = 0
        if 'Other' in topics:
            topic_other = 1
        else:
            topic_other = 0
    else:
        topic_calibration = 0
        topic_absco = 0
        topic_retrievalAlgorithm = 0
        topic_validation = 0
        topic_uncertainty = 0
        topic_urbanLocal = 0
        topic_atmosphericInversion = 0
        topic_carbonClimateInteractions = 0
        topic_carbonWaterInteractions = 0
        topic_societalImpacts = 0
        topic_other = 0
    authorString = ''
    for thisAuthorID in authorIDs:
        db.execute(
            'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
        aRow = db.fetchall()
        if thisAuthorID == authorIDs[0]:
            name = '%s, %s.' % (
                aRow[0]['lastName'], aRow[0]['firstInitial'])
            if aRow[0]['middleInitial'] != None:
                name += '%s., ' % aRow[0]['middleInitial']
            else:
                name += ', '
        else:
            name = '%s. ' % aRow[0]['firstInitial']
            if aRow[0]['middleInitial'] != None:
                name += '%s. ' % aRow[0]['middleInitial']
            name += '%s, ' % aRow[0]['lastName']
        if thisAuthorID == authorIDs[-1] and len(authorIDs) > 1:
            authorString += 'and %s' % name
        else:
            authorString += name
    authorString = authorString[0:-2]
    db.execute('UPDATE publications SET sID=%s, fullAuthorIDs=%s, title=%s, year=%s, iID=%s, aID=%s, jID=%s, volume=%s, number=%s, pages=%s, doi=%s, authorString=%s, product_l1Radiance=%s, product_l2Xco2=%s, product_l2SIF=%s, product_l3Xco2=%s, product_l3Sif=%s, product_l4Flux=%s, product_other=%s, topic_calibration=%s, topic_absco=%s, topic_retrievalAlgorithm=%s, topic_validation=%s, topic_uncertainty=%s, topic_urbanLocal=%s, topic_atmosphericInversion=%s, topic_carbonClimateInteractions=%s, topic_carbonWaterInteractions=%s, topic_societalImpacts=%s,  topic_other=%s, country=%s WHERE pID=%s',
               (sID, str(authorIDs), title, year, iID, aID, jID, volume, number, pages, doi, authorString, product_l1Radiance, product_l2Xco2, product_l2SIF, product_l3Xco2, product_l3Sif, product_l4Flux, product_other, topic_calibration, topic_absco, topic_retrievalAlgorithm, topic_validation, topic_uncertainty, topic_urbanLocal, topic_atmosphericInversion, topic_carbonClimateInteractions, topic_carbonWaterInteractions, topic_societalImpacts,  topic_other, country, pID,))
    message = 'Thank you for updating the publication.'
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/update-confirm.html', menuFile=menuFile, footerFile=footerFile, message=message)


# Assign Publication Form


@app.route('/review')
def assign_publication(db):
    db.execute(
        'SELECT CONCAT(first, " ", last) AS name, cID, email FROM contacts ORDER BY name ASC')
    cRow = db.fetchall()
    db.execute('SELECT nID, title, authors, journal, cID, reviewStatus, link FROM newPublications WHERE reviewStatus = "unassigned"')
    pRow = db.fetchall()
    newPubCount = db.rowcount
    if newPubCount > 0:
        nIDs = []
        for n in pRow:
            nIDs.append(str(n['nID']))
        nIDs = ','.join(nIDs)
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/review.html', menuFile=menuFile, footerFile=footerFile, message=None, cRow=cRow, pRow=pRow, needLink=0, nIDs=nIDs)
    else:
        message = 'There are currently no new publications.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/review.html', menuFile=menuFile, footerFile=footerFile, message=message, cRow=None, pRow=None, nIDs=None, needLink=0)


@app.route('/review', method='POST')
def do_assign_publication(db):
    nIDs = request.forms.get('nIDs')
    nIDlist = nIDs.split(',')
    values = []
    for n in nIDlist:
        try:
            thisDisposition = request.forms.getall(n + '-disposition')
            comments = request.forms.get(n + '-comments')
            values.append([thisDisposition[0], comments])
        except (IndexError, TypeError) as e:
            pass
    for thisNewPub in values:
        nID = thisNewPub[0].split('-')[0]
        comments = thisNewPub[1]
        reviewStatus = thisNewPub[0].split('-')[1]
        if reviewStatus == 'rejected':
            db.execute(
                'UPDATE newPublications SET reviewStatus="rejected", comments=%s WHERE nID=%s', (comments, nID,))
        elif reviewStatus == 'valid':
            db.execute(
                'UPDATE newPublications SET reviewStatus="valid", comments=%s WHERE nID=%s', (comments, nID,))
            db.execute(
                'SELECT title, link, comments FROM newPublications WHERE nID=%s', (nID,))
            pub = db.fetchone()
            title = pub['title']
            link = pub['link']
            comments = pub['comments']
            toaddr = ['person-one@mail.com', 'person-two@mail.com']
            server = smtplib.SMTP('localhost', 25)
            server.ehlo()
            fromaddr = 'noreply@mail.com'
            subject = 'New Publication Reviewed & Approved'
            msg = MIMEMultipart()
            msg['From'] = fromaddr
            msg['To'] = ', '.join(toaddr)
            msg['Subject'] = subject
            body = 'A new publication has been reviewed and can be added to the publication list.  Please visit the <a href="https://your-url.com/add">add a publication page</a> and add this to the Publications website.'
            body += '<br><br>'
            body += '<strong>Title:</strong> %s' % title
            body += '<br><br>'
            body += '<strong><a href="%s">Link</a></strong>' % link
            body += '<br><br>'
            body += '<strong>Comments:</strong> %s' % comments
            body += '<br>'
            msg.attach(MIMEText(body, 'html', 'utf-8'))
            text = msg.as_string()
            try:
                server.sendmail(fromaddr, toaddr, text)
                server.close
                print('Message sent')
            except:
                print('Message failed to send.')
        else:
            message = 'Nothing to update.'
            menuFile = 'site/includes/menu.html'
            footerFile = 'site/includes/footer.html'
            return template('site/review.html', menuFile=menuFile, footerFile=footerFile, message=message, needLink=0)
    message = 'Thank you for updating the publication.'
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/review.html', menuFile=menuFile, footerFile=footerFile, message=message, needLink=1)

# Highlights area


@app.route('/highlights-pending')
def highlights_pending(db):
    db.execute('SELECT p.pID, p.title, j.jName, p.fullAuthorIds, p.doi, p.year FROM publications p, journals j, highlights h WHERE p.pID=h.pID AND h.instance IS NULL AND p.jID=j.jID AND p.reviewed=1 ORDER BY p.dateSubmitted ASC')
    if db.rowcount > 0:
        pRow = list(db.fetchall())
        for index, thisRow in enumerate(pRow):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            pRow[index] = thisRow
        db.execute(
            'SELECT CONCAT(first, " ", last) AS name, cID FROM contacts')
        cRow = db.fetchall()
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-pending.html', menuFile=menuFile, footerFile=footerFile, pRow=pRow, cRow=cRow, message=None)
    else:
        message = 'There are currently no highlights in pending status.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-pending.html', menuFile=menuFile, footerFile=footerFile, message=message, pRow=None, cRow=None)


@app.route('/highlights-pending', method='POST')
def do_highlights_pending(db):
    pID = request.forms.getall('pID')
    assignee = request.forms.getall('assignee')
    ranking = request.forms.getall('rank')
    instance = datetime.datetime.now().strftime('%y%m%d')
    title = request.forms.getall('title')
    doi = request.forms.getall('doi')
    for index, p in enumerate(pID):
        if ranking[index] != '':
            if assignee[index] != '':
                db.execute('UPDATE highlights SET ranking=%s, instance=%s, cID=%s WHERE pID=%s',
                           (ranking[index], instance, assignee[index], p,))
            else:
                db.execute('UPDATE highlights SET ranking=%s, instance=%s WHERE pID=%s',
                           (ranking[index], instance, p, ))
            if ranking[index] != '3':
                db.execute('SELECT email FROM contacts WHERE cID=%s',
                           (assignee[index],))
                toaddr = db.fetchone()['email']
                server = smtplib.SMTP('localhost', 25)
                server.ehlo()
                fromaddr = 'noreply@mail.com'
                subject = 'Publication Highlight Assignment'
                msg = MIMEMultipart()
                msg['From'] = fromaddr
                msg['To'] = toaddr
                msg['Subject'] = subject
                body = 'You have an assignment to create a publiation highlight slide.'
                body += '<br/>'
                body += 'Title: %s' % title[index]
                body += '<br>'
                if doi != None:
                    body += 'DOI: <a href="https://dx.doi.org/%s">%s</a>' % (
                        doi[index], doi[index])
                    body += '<br/>'
                body += 'Please visit the <a href="https://your-url.com/highlights-inprogress">In-Progress Highlights page</a> and upload a highlight slide when it is available'
                body += '<br/>You can use the <a href="https://your-url.com/template.pptx">slide template</a> to create your highlight slide'
                msg.attach(MIMEText(body, 'html', 'utf-8'))
                text = msg.as_string()
                try:
                    server.sendmail(fromaddr, toaddr, text)
                    server.close
                    print('Message sent')
                except:
                    print('Message failed to send.')
    message = 'Thank you for assigning highlights.'
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/highlights-pending.html', menuFile=menuFile, footerFile=footerFile, message=message)


@app.route('/highlights-graveyard')
def highlights_graveyard(db):
    db.execute('SELECT p.pID, p.title, j.jName, p.fullAuthorIds, p.doi, p.year FROM publications p, journals j, highlights h WHERE p.pID=h.pID AND h.instance IS NOT NULL AND p.jID=j.jID AND h.ranking=3 ORDER BY p.dateSubmitted ASC')
    if db.rowcount > 0:
        pRow = list(db.fetchall())
        for index, thisRow in enumerate(pRow):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            pRow[index] = thisRow
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-graveyard.html', menuFile=menuFile, footerFile=footerFile, pRow=pRow, message=None)
    else:
        message = 'There are no publications in the graveyard.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-graveyard.html', menuFile=menuFile, footerFile=footerFile, message=message, pRow=None)


@app.route('/highlights-graveyard', method='POST')
def do_highlights_graveyard(db):
    pID = request.forms.get('pID')
    db.execute(
        'UPDATE highlights SET ranking=NULL, instance=NULL, cID=NULL WHERE pID=%s', (pID,))
    message = 'This publication has been moved back to "pending" status.'
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/highlights-graveyard.html', menuFile=menuFile, footerFile=footerFile, message=message)


@app.route('/highlights-inprogress')
def highlights_inprogress(db):
    db.execute('SELECT p.pID, p.title, h.ranking, CONCAT(c.first, " ", c.last) AS assignee, j.jName, p.fullAuthorIds, p.doi, p.year FROM publications p, journals j, highlights h, contacts c WHERE h.cID=c.cID AND p.pID=h.pID AND h.instance IS NOT NULL AND p.jID=j.jID AND h.ranking IN (1,2) AND h.filename IS NULL ORDER BY p.dateSubmitted ASC')
    if db.rowcount > 0:
        pRow = list(db.fetchall())
        for index, thisRow in enumerate(pRow):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            pRow[index] = thisRow
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-inprogress.html', menuFile=menuFile, footerFile=footerFile, pRow=pRow, message=None)
    else:
        message = 'There are no publications in-progress.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-inprogress.html', menuFile=menuFile, footerFile=footerFile, message=message, pRow=None)


@app.route('/highlights-inprogress', method='POST')
def do_highlights_inprogress(db):
    pID = request.forms.get('pID')
    action = request.forms.get('action')
    print(action)
    if action == 'send-to-graveyard':
        db.execute(
            'UPDATE highlights SET ranking=3, cID=NULL WHERE pID=%s', (pID,))
        message = 'This publication has been moved back to the graveyard.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-inprogress.html', menuFile=menuFile, footerFile=footerFile, message=message)
    elif action == 'submit-slide':
        upload = request.files.get('slidefile')
        # path to your slides directory in the webroot
        filePath = '/slides/%s' % upload.filename
        upload.save(filePath)
        fName = os.path.basename(filePath)
        db.execute('UPDATE highlights SET filename=%s WHERE pID=%s',
                   (fName, pID,))
        message = 'The slide for this highlight has been updated and moved to "completed" status.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-inprogress.html', menuFile=menuFile, footerFile=footerFile, message=message)


@app.route('/highlights-completed')
def highlights_completed(db):
    db.execute('SELECT p.pID, p.title, h.ranking, CONCAT(c.first, " ", c.last) AS assignee, j.jName, p.fullAuthorIds, p.doi, p.year, h.filename FROM publications p, journals j, highlights h, contacts c WHERE h.cID=c.cID AND p.pID=h.pID AND p.jID=j.jID AND h.filename IS NOT NULL ORDER BY p.dateSubmitted ASC')
    if db.rowcount > 0:
        pRow = list(db.fetchall())
        for index, thisRow in enumerate(pRow):
            getAuthorArray = json.loads(thisRow['fullAuthorIds'])
            authorList = ''
            for thisAuthorID in getAuthorArray:
                db.execute(
                    'SELECT lastName, firstInitial, middleInitial FROM authors WHERE aID=%s', (thisAuthorID,))
                aRow = db.fetchall()
                if thisAuthorID == getAuthorArray[0]:
                    name = '%s, %s.' % (
                        aRow[0]['lastName'], aRow[0]['firstInitial'])
                    if aRow[0]['middleInitial'] != None:
                        name += '%s., ' % aRow[0]['middleInitial']
                    else:
                        name += ', '
                else:
                    name = '%s. ' % aRow[0]['firstInitial']
                    if aRow[0]['middleInitial'] != None:
                        name += '%s. ' % aRow[0]['middleInitial']
                    name += '%s, ' % aRow[0]['lastName']
                if thisAuthorID == getAuthorArray[-1] and len(getAuthorArray) > 1:
                    authorList += 'and %s' % name
                else:
                    authorList += name
            authorList = authorList[0:-2]
            thisRow['authors'] = authorList
            pRow[index] = thisRow
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-completed.html', menuFile=menuFile, footerFile=footerFile, pRow=pRow, message=None)
    else:
        message = 'There are no completed highlights.'
        menuFile = 'site/includes/menu.html'
        footerFile = 'site/includes/footer.html'
        return template('site/highlights-completed.html', menuFile=menuFile, footerFile=footerFile, message=message, pRow=None)

@app.route('/reports')
def reports(db):
    menuFile = 'site/includes/menu.html'
    footerFile = 'site/includes/footer.html'
    return template('site/reports.html', menuFile=menuFile, footerFile=footerFile)

# Reports
@app.route('/api/publist', method='GET')
def publist_report(db):
    db.execute('SELECT p.authorString, p.title, j.jName, p.volume, p.number, p.pages, p.year, p.doi FROM publications p, journals j WHERE p.jID=j.jID ORDER BY p.year, p.authorString ASC')
    results = db.fetchall()

    info = []
    for result in results:
        targetInfo = {
            'authorString': result['authorString'],
            'title': result['title'],
            'jName': result['jName'],
            'volume': result['volume'],
            'number': result['number'],
            'pages': result['pages'],
            'year': result['year'],
            'doi': result['doi']
        }
        info.append(targetInfo)
        reportFilename = 'reports/publications.csv'
        openFile = open(reportFilename, 'w')
        file = csv.writer(openFile, delimiter=',', quotechar='"')
        header = ['Authors', 'Title', 'Journal Names',
                  'Volume', 'Number', 'Pages', 'Year', 'DOI']
        file.writerow(header)
        for dataPoint in info:
            dataRow = [dataPoint['authorString'], dataPoint['title'], dataPoint['jName'],
                       dataPoint['volume'], dataPoint['number'], dataPoint['pages'], dataPoint['year'], dataPoint['doi']]
            file.writerow(dataRow)
        openFile.close()

    return static_file('publications.csv', root='reports', download='publications.csv')

run(app, host=webhost, port=webport, debug=True)
