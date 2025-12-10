async function val_doi() {
  var url = "https://api.crossref.org/works/" + document.getElementById("doiLink").value;
  var doiInfo;
  try {
	await $.getJSON(url, function(json){ 
		doiInfo = json;
	});
  } catch(error) {
	alert('Unknown DOI.  Please enter fields manually.');
  }

  if(doiInfo.status == "ok") {
	if(doiInfo.message.author != undefined) {
		var authors = "";
		var i;
		for(i = 0; i < doiInfo.message.author.length; i++) {
			authors += (doiInfo.message.author[i].given.substring(1,2) != "." ? 
			doiInfo.message.author[i].given.substring(0,1) + ".": 
			doiInfo.message.author[i].given);
			authors += (" " + doiInfo.message.author[i].family);
			if(i != (doiInfo.message.author.length - 1)) {
				authors += ", ";
			}
		}
		document.getElementById("authors").value = authors;
	}

	if(doiInfo.message.title != undefined) {
		document.getElementById("title").value   = doiInfo.message.title;
	}

	if(doiInfo.message["container-title"] != undefined) { 
		var isFound = false;
		var journals = document.getElementById("journal1").options;
		for(i = 0; i < journals.length; i++) {
			if(doiInfo.message["container-title"][0] == journals[i].text ||
			doiInfo.message["container-title"][1] == journals[i].text) {
				journals[i].selected = true;
				isFound = true;
				break;
			}
		}
		if(isFound == false) {
			document.getElementById("journal2").value = doiInfo.message["container-title"][1];
		}
	}

	document.getElementById("volume").value  = doiInfo.message.volume;

	if(doiInfo.message.issue != undefined) {
		document.getElementById("number").value  = doiInfo.message.issue;
	}     

	if(doiInfo.message.page != undefined) {
		document.getElementById("pages").value  = doiInfo.message.page;
	}     

	if(doiInfo.message.DOI != undefined) {    
		document.getElementById("doi").value     = doiInfo.message.DOI;
	}   

	if(doiInfo.message.issued != undefined) {  
		document.getElementById("year").value    = doiInfo.message.issued["date-parts"][0][0];
	}
  } else {
	  alert('Unknown DOI.  Please enter fields manually.');
  }
  return false;
}
