function reject_form() {
          return false;
        }
      
        function accept_form() {
          return true;
        }
      
        function val_form(frm) {
            var getRanks = document.getElementsByName("rank");
            var getAssignees = document.getElementsByName("assignee");
            for (var i=0; i < getRanks.length; i++) {
                if(getRanks[i].value == "2" || getRanks[i].value == "1"){
                    if(getAssignees[i].value == "") {
			alert("You must assign a reviewer to every 'definetly' or 'maybe' publication you rank.");
                        return reject_form();
                    }
                }
            }
            return accept_form();
        }

