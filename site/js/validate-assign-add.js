                function reject_form() {
                        return false;
                }

                function accept_form() {
                        return true;
                }

                function val_form(frm) {
                        if(frm.link.value == "") {
                                alert("Link is a required field.");
                                frm.link.focus();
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
                        if(frm.journal.value == "") {
                        	alert("Journal is a required field.");
				frm.journal.focus();
				return reject_form();
                	}
                        return accept_form();
                }

