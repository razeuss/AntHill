// switch backgrounds
let currentBg = 1; 
const introSection = document.querySelector('.intro'); 

setInterval(() => {
    // Remove current background
    introSection.classList.remove(`bg-${currentBg}`);
    
    currentBg = currentBg < 4 ? currentBg + 1 : 1; // Cycle 

    // new background class
    introSection.classList.add(`bg-${currentBg}`);
}, 4000); // Change background 

  