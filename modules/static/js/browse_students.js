function toggleDropdown() {
    const dropdown = document.getElementById("dropdown");
    dropdown.style.display = dropdown.style.display === "block" ? "none" : "block";
}

window.onclick = function(event) {
    if (!event.target.matches('.profile-menu button')) {
        document.getElementById("dropdown").style.display = "none";
    }
};

function navigateToProfile(studentId) {
    const profilePage = `/student-profile/${studentId}`;
    window.location.href = profilePage; // Redirect to the student's profile page
}

document.getElementById('studentSearch').addEventListener('input', function () {
const query = this.value.toLowerCase();
const cards = document.querySelectorAll('.student-card');
cards.forEach(card => {
    const name = card.querySelector('h3').textContent.toLowerCase();
    const course = card.querySelector('p').textContent.toLowerCase();
    const skills = Array.from(card.querySelectorAll('.skills span')).map(skill => skill.textContent.toLowerCase());
    
    // Check if the query matches the name, course, or any skill
    if (name.includes(query) || course.includes(query) || skills.some(skill => skill.includes(query))) {
        card.style.display = '';
    } else {
        card.style.display = 'none';
    }
});
});