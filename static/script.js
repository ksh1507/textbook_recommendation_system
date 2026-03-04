document.getElementById("year_sem").addEventListener("change", function() {
  const yearSem = this.value;
  const subjectSelect = document.getElementById("subject");

  fetch("/get_subjects", {
    method: "POST",
    headers: {"Content-Type": "application/x-www-form-urlencoded"},
    body: "year_sem=" + encodeURIComponent(yearSem)
  })
  .then(response => response.json())
  .then(subjects => {
    subjectSelect.innerHTML = '<option value="">--Select Subject--</option>';
    subjects.forEach(sub => {
      const opt = document.createElement("option");
      opt.value = sub;
      opt.textContent = sub;
      subjectSelect.appendChild(opt);
    });
  });
});
