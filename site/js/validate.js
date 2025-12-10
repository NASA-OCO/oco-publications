		function radio_is_chosen(radio) {
                	if(radio.length == undefined && radio.checked) return true;
                	for(var i = 0; i < radio.length; i++) {
                        	if(radio[i].checked) return true;
                	}
                	return false;
                }

                function reject_form() {
                        return false;
                }

                function accept_form() {
                        return true;
                }

                function val_form(frm) {
                        if(!radio_is_chosen(frm.status)) {
                        alert("Status is a required choice.");
                        return reject_form();
                        }
                        if(!radio_is_chosen(frm.topics)) {
                                alert("Please select at least one topic.");
                                return reject_form();
                        }                        
                        if(!radio_is_chosen(frm.products)) {
                                alert("Please select at least one product.");
                                return reject_form();
                        }                        
                        if(frm.authors.value == "") {
                                alert("Authors is a required field.");
                                frm.authors.focus();
                                return reject_form();
                        }
                        if(frm.title.value == "") {
                                alert("Title is a required field.");
                                frm.title.focus();
                                return reject_form();
                        }
                        if(frm.country.value == "") {
                                alert("First author institution country is a required field.");
                                frm.title.focus();
                                return reject_form();
                        }
                        if(frm.journal1[frm.journal1.selectedIndex].value == "" && frm.journal2.value == "") {
                        alert("Journal must be chosen from list or entered manually.");
                        return reject_form();
                        }
                        if(frm.journal1[frm.journal1.selectedIndex].value != "" && frm.journal2.value != "") {
                                alert("Journal must be chosen from list or entered manually, not both.");
                                return reject_form();
                        }
                        if(frm.year.value == "") {
                                alert("Year is a required field.");
                                frm.year.focus();
                                return reject_form();
                        }
                        if(!radio_is_chosen(frm.instrument)) {
                        alert("Instrument is a required choice.");
                        return reject_form();
                        }
                        if(frm.doi.value == "" && frm.status.value == "1") {
                        alert("DOI is a required field if the status is 'published'.");
                        frm.doi.focus();
                        return reject_form();
                        }
                        if(frm.doi.value == "" && frm.status.value == "3") {
                        alert("DOI is a required field if the status is 'in press'.");
                        frm.doi.focus();
                        return reject_form();
                        }
                        return accept_form();
                }

