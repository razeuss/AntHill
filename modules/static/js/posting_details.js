document.addEventListener("DOMContentLoaded", function() {
    const buttons = document.querySelectorAll('.tab-buttons');
    const applicants = document.getElementById('applicants');
    const job_details = document.getElementById('job_details');
    const invited = document.getElementById('invited');

  
    buttons[0].classList.add('active');
    job_details.style.display = 'block';  
    applicants.style.display = 'none';
    invited.style.display = 'none';     

    
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            
            buttons.forEach(btn => btn.classList.remove('active'));

            
            this.classList.add('active');

           
            if (this.id === 'details_button') {
                job_details.style.display = 'block';  
                applicants.style.display = 'none';
                invited.style.display = 'none';    
            } else if (this.id === 'applicants_button') {
                job_details.style.display = 'none';   
                applicants.style.display = 'block'; 
                invited.style.display = 'none'; 
            } else {
                job_details.style.display = 'none';   
                applicants.style.display = 'none';
                invited.style.display = 'block';  
            }
        });
    });
});


document.addEventListener("DOMContentLoaded", function() {
    const buttons = document.querySelectorAll('.tab-button-h');
    const job_details = document.getElementById('job_details');

  
    buttons[0].classList.add('active');
    job_details.style.display = 'block';  

});