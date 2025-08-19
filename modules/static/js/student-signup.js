// ================================ Global Variables ===================================================================
let sectionNumber = 1;
let globalSkills = [];
const inputFieldsContainer = document.getElementById("input_fields");
const sectionElement = document.getElementById("section");
const titleElement = document.getElementById("title");
const titleDescriptionElement = document.getElementById("title_description");

// ================================ Input Page Templates for each Section ===================================================================
const inputFieldsSection1 = `
    <label>Email</label>
    <input type="email" id="email" class="form-control" placeholder="Enter your email" readonly>
    <br/>
    <label>Name</label>
    <input type="text" id="name" class="form-control" placeholder="Enter your full name" readonly>
    <br/>
    <label>Contact Info</label>
    <input type="tel" id="contact_info" class="form-control" placeholder="Enter your contact info">
    <br/>
    <label>Year Level</label>
    <select id="year_level" class="form-control">
        <option value="" disabled selected>Select Year Level</option>
    </select>
    <br/>
    <label>Course</label>
    <input type="text" id="course" class="form-control" placeholder="Enter your course">
    <br/>
    <label>Password</label>
    <input type="password" id="password" class="form-control" placeholder="Enter your password">
    <br/>
    <label>Confirm Password</label>
    <input type="password" id="confirm_password" class="form-control" placeholder="Confirm your password">
    <br/>
    <button type="button" id="continue-btn" class="btn continue-btn" style="background-color:#7A0019; color: white;">Continue</button>
`;

const inputFieldsSection2 = `
    <div class="section-container">
        <div>
            <label for="skill_search">Search Skills</label>
            <div class="relative">
                <input type="text" id="skill_search" style="width: 100%; padding: 0.5rem; margin-top: 0.5rem; border: 1px solid #AFAFAF; border-radius: 9999px; font-size: 1rem;" placeholder="Search for skills">
            </div>
        </div>
        <br>
        <div class="results-container">
            <div class="results-header">
                <span>Results</span>
                <hr>
            </div>
            <div id="skills"></div>
        </div>
        <br>
        <div class="selected-container">
            <div class="selected-header">
                <span>Selected</span>
                <hr>
            </div>
            <div id="selected_skills"></div>
        </div>
        <button type="button" id="continue-btn" class="btn continue-btn" style="background-color:#7A0019; color: white;">Continue</button>
    </div>
`;

const inputFieldsSection3 = `
    <div class="job-category-container" style="position: relative;">
        <label for="job-category" class="form-label">Choose job category</label>
        <div class="dropdown">
            <button 
                class="btn btn-outline-secondary w-100 d-flex justify-content-between align-items-center" 
                type="button" 
                id="jobCategoryDropdown" 
                data-bs-toggle="dropdown" 
                aria-expanded="false"
            >
                <span id="selectedJobCategoryText">Select Job Category</span>
                <span class="dropdown-toggle-icon">▼</span>
            </button>
            <ul class="dropdown-menu w-100" aria-labelledby="jobCategoryDropdown">
                <li><a class="dropdown-item" href="#" data-value="one-time">One-time job</a></li>
                <li><a class="dropdown-item" href="#" data-value="part-time">Part-time job</a></li>
                <li><a class="dropdown-item" href="#" data-value="on-the-job">On-the-job Training</a></li>
            </ul>
        </div>
        <p id="job-category-error" class="error-message" style="color: red; display: none;">Please select a job category</p>
    </div>
    <button type="button" id="continue-btn" class="btn continue-btn" style="background-color:#7A0019; color: white; margin-top: 15px;">Continue</button>
`;

const inputFieldsSection4A = `
    <div class="availability-container">        
        <div class="days-container">
            ${['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                .map(day => generateDaySelectionHTML(day)).join('')}
        </div>
        
        <button type="button" id="continue-btn" class="btn continue-btn" style="background-color:#7A0019; color: white;">Continue</button>
    </div>
`;

const inputFieldsSection4B = `
    <div class="space-y-2">
        <div style="display: flex; align-items: center;">
            <span style="color: #9D9D9D; margin-right: 10px;">Select Start Date</span>
            <hr style="flex-grow: 1; height: 1px; background-color: #9D9D9D; border: none;"/>
        </div>
        <div class="datepicker date input-group">
            <input type="text" placeholder="Start Date" class="form-control" id="start-date">
            <div class="input-group-append">
                <span class="input-group-text"><i class="fa fa-calendar"></i></span>
            </div>
        </div>
    </div>
    <br>
    <div class="space-y-2">
        <div style="display: flex; align-items: center;">
            <span style="color: #9D9D9D; margin-right: 10px;">Select End Date</span>
            <hr style="flex-grow: 1; height: 1px; background-color: #9D9D9D; border: none;"/>
        </div>
        <div class="datepicker date input-group">
            <input type="text" placeholder="End Date" class="form-control" id="end-date">
            <div class="input-group-append">
                <span class="input-group-text"><i class="fa fa-calendar"></i></span>
            </div>
        </div>
    </div>
    <br>
    <button type="button" id="continue-btn" class="btn continue-btn" style="background-color:#7A0019; color: white;">Continue</button>
`;

// ================================ Initialize Page ===================================================================
window.onload = function() {    
    loadSection1();
};

// ================================ Load Section ===================================================================
function loadSection1() {
    sectionNumber = 1;
    sectionElement.innerHTML = "1/4    Set up your profile";
    titleElement.innerHTML = "Personal Information";
    titleDescriptionElement.innerHTML = "Please provide us with your Course, Year Level, and Phone Number";

    inputFieldsContainer.innerHTML = inputFieldsSection1;

    const yearLevelDropdown = document.getElementById('year_level');
    for (let i = 1; i <= 5; i++) {
        let option = document.createElement('option');
        option.value = i;
        option.textContent = `${i}`;
        yearLevelDropdown.appendChild(option);
    }

    fetch('/signup/get_session_data')
        .then(response => response.json())
        .then(data => {
            document.getElementById("email").value = data.email || '';
            document.getElementById("name").value = data.username || '';
        })
        .catch(error => {
            console.error('Error fetching session data:', error);
        });

    document.getElementById('continue-btn').addEventListener('click', () => {
        const contactInfo = document.getElementById('contact_info').value;
        const yearLevel = document.getElementById('year_level').value;
        const course = document.getElementById('course').value;
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirm_password').value;

        const errorMessageDiv = document.getElementById('error-message');

        if (!contactInfo || !yearLevel || !course || !password || !confirmPassword) {
            if (!errorMessageDiv) {
                const errorDiv = document.createElement('div');
                errorDiv.id = 'error-message';
                errorDiv.style.color = 'red';
                errorDiv.textContent = 'Please fill in all fields';
                document.getElementById('password').insertAdjacentElement('afterend', errorDiv);
            }
            return;
        }

        if (password !== confirmPassword) {
            if (!errorMessageDiv) {
                const errorDiv = document.createElement('div');
                errorDiv.id = 'error-message';
                errorDiv.style.color = 'red';
                errorDiv.textContent = 'Passwords do not match';
                document.getElementById('password').insertAdjacentElement('afterend', errorDiv);
            }
            return;
        }

        function isSecurePassword(password) {
            const minLength = 8;
            const hasUppercase = /[A-Z]/.test(password);
            const hasLowercase = /[a-z]/.test(password);
            const hasNumber = /\d/.test(password);
            const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

            return password.length >= minLength && hasUppercase && hasLowercase && hasNumber && hasSpecialChar;
        }

        if (!isSecurePassword(password)) {
            if (!errorMessageDiv) {
                const errorDiv = document.createElement('div');
                errorDiv.id = 'error-message';
                errorDiv.style.color = 'red';
                errorDiv.textContent = 'Password must be at least 8 characters long and include at least one uppercase letter, one lowercase letter, one number, and one special character.';
                document.getElementById('password').insertAdjacentElement('afterend', errorDiv);
            }
            return;
        }

        if (errorMessageDiv) {
            errorMessageDiv.remove();
        }

        const userData = {
            contact_info: contactInfo,
            year_level: yearLevel,
            course: course,
            password: password
        };

        fetch('/student/section_1_to_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(userData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                loadSection2();
            } else {
                alert(data.message || 'Failed to save your data');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while saving your data');
        });
    });
}



function loadSection2() {
    sectionNumber = 2;
    sectionElement.innerHTML = "2/4    Set up your profile";
    titleElement.innerHTML = "Skills";
    titleDescriptionElement.innerHTML = "Choose skills that will show employers what you can offer.";
    inputFieldsContainer.innerHTML = inputFieldsSection2;
    
    fetchSkills();

    document.getElementById('continue-btn').addEventListener('click', () => {
        const selectedSkillButtons = document.querySelectorAll('#selected_skills button');
        console.log(selectedSkillButtons);
        
        if (selectedSkillButtons.length === 0) {
            alert('Please select at least one skill');
            return;
        }

        const selectedSkills = Array.from(selectedSkillButtons).map(btn => btn.dataset.skillId);
    
        fetch('/student/section_2_to_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ skills: selectedSkills })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                loadSection3();
            } else {
                alert(data.message || 'Failed to save your skills');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while saving your skills');
        });
    });
}

function loadSection3() {
    sectionNumber = 3;
    sectionElement.innerHTML = "3/4    Set up your profile";
    titleElement.innerHTML = "Job Category";
    titleDescriptionElement.innerHTML = "Select the type of job opportunity you're interested in. This helps us match you with the most suitable opportunities.";
    
    inputFieldsContainer.innerHTML = inputFieldsSection3;

    const selectedJobCategoryText = document.getElementById('selectedJobCategoryText');
    const dropdownItems = document.querySelectorAll('.dropdown-item');
    const jobCategoryError = document.getElementById('job-category-error');
    let selectedJobCategory = null;

    dropdownItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            const selectedValue = this.getAttribute('data-value');
            const selectedText = this.textContent;
            
            selectedJobCategoryText.textContent = selectedText;
            selectedJobCategory = selectedValue;
            
            jobCategoryError.style.display = 'none';
        });
    });

    document.getElementById('continue-btn').addEventListener('click', ()=>{
        if (!selectedJobCategory) {
            jobCategoryError.style.display = 'block';
            return;
        }

        fetch('/signup/section_3_to_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                job_category: selectedJobCategory
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                if (selectedJobCategory === 'on-the-job') {
                    loadSection4B();
                } else {
                    loadSection4A();
                }
            } else {
                console.error('Error updating session:', data.message);
                alert('Failed to update session. Please try again.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        });
    });
}

function loadSection4A() {
    sectionNumber = 4;
    sectionElement.innerHTML = "4/4    Final Step";
    titleElement.innerHTML = "Availability";
    titleDescriptionElement.innerHTML = "Select the days and times you are available";
    
    inputFieldsContainer.innerHTML = inputFieldsSection4A;
    
    initializeAvailabilitySection();

    document.getElementById('continue-btn').addEventListener('click', () => {
        const availabilityData = collectAvailabilityData4A();
        console.log(availabilityData)
        if (availabilityData.length === 0) {
            alert('Please select at least one availability slot');
            return;
        }
    
        fetch('/signup/section4A_to_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ availability: availabilityData })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                fetch('/signup/finishSignupA', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                })
                .then(response => {
                    if (response.redirected) {
                        window.location.href = response.url;
                    }
                })
                .catch(error => {
                    console.error('Error during final signup:', error);
                    alert('An error occurred during signup. Please try again.');
                });
            } else {
                console.error('Error updating session:', data.message);
                alert('Failed to update session. Please try again.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        });
    });
}

function loadSection4B() {
    sectionNumber = 4;
    sectionElement.innerHTML = "4/4    Set up your profile";
    titleElement.innerHTML = "Availability";
    titleDescriptionElement.innerHTML = "Select your On-the-Job Training dates";
    
    inputFieldsContainer.innerHTML = inputFieldsSection4B;

    $('.datepicker').datepicker({
        format: 'dd/mm/yyyy',
        autoclose: true,
        orientation: 'bottom auto'
    });    

    document.getElementById('continue-btn').addEventListener('click', function() {
        const startDate = document.getElementById('start-date').value;
        const endDate = document.getElementById('end-date').value;
    
        if (!startDate || !endDate) {
            alert('Please select both start and end dates');
            return;
        }
    
        const startDateParts = startDate.split('/');
        const endDateParts = endDate.split('/');
    
        const startDateObj = new Date(startDateParts[2], startDateParts[1] - 1, startDateParts[0]);
        const endDateObj = new Date(endDateParts[2], endDateParts[1] - 1, endDateParts[0]);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
    
        if (startDateObj <= today) {
            alert('The start date must be after today');
            return;
        }
    
        if (startDateObj >= endDateObj) {
            alert('The start date must be earlier than the end date');
            return;
        }
    
        const availabilityData = collectAvailabilityData4B();
    
        fetch('/signup/section4B_to_session', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ availability: availabilityData })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                // Handle success
            } else {
                console.error('Error updating session:', data.message);
                alert('Failed to update session. Please try again.');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred. Please try again.');
        });
    });
}

// ================================ Skills Implementation ===================================================================

function createSkillButton(skill) {
    const skillButton = document.createElement('button');
    skillButton.textContent = skill.name;
    skillButton.style.padding = '0.5rem 1rem';
    skillButton.style.borderRadius = '9999px';
    skillButton.style.border = '1px solid #AFAFAF';
    skillButton.style.fontSize = '1rem';
    skillButton.style.background = 'transparent';
    skillButton.style.color = '#000';
    skillButton.style.margin = '0.25rem'; // Added margin
    skillButton.dataset.skillId = skill.id;
    skillButton.addEventListener('click', () => {
        addSelectedSkill(skill);
    });
    return skillButton;
}

function createSelectedSkillButton(skill) {
    const skillButton = document.createElement('button');
    skillButton.style.padding = '0.5rem 1rem';
    skillButton.style.borderRadius = '9999px';
    skillButton.style.border = '1px solid #AFAFAF';
    skillButton.style.fontSize = '1rem';
    skillButton.style.background = 'transparent';
    skillButton.style.color = '#000';
    skillButton.style.margin = '0.25rem';

    const text = document.createTextNode(skill.name);
    skillButton.appendChild(text);
    
    const removeIcon = document.createElement('span');
    removeIcon.textContent = '×';
    removeIcon.style.cursor = 'pointer';
    removeIcon.style.marginLeft = '0.5rem'; // Space between text and icon
    removeIcon.addEventListener('click', (e) => {
        e.stopPropagation();
        removeSelectedSkill(skillButton);
    });
    skillButton.appendChild(removeIcon);
    
    skillButton.dataset.skillId = skill.id;
    skillButton.addEventListener('click', () => {
        removeSelectedSkill(skillButton);
    });
    return skillButton;
}

function fetchSkills() {
    const url = '/skills?search=';

    const options = {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    };

    fetch(url, options)
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }

        return response.json();
      })
      .then(data => {
        globalSkills = data;

        const skillsContainer = document.getElementById('skills');
        const selectedSkillsContainer = document.getElementById('selected_skills');

        skillsContainer.innerHTML = '';

        const selectedSkillIds = Array.from(
          selectedSkillsContainer.querySelectorAll('button')
        ).map(btn => btn.dataset.skillId);
  
        // Filter out already selected skills
        const availableSkills = globalSkills.filter(skill =>
          !selectedSkillIds.includes(skill.id.toString())
        );
  
        const limitedSkills = globalSkills
        .filter(skill => !selectedSkillIds.includes(skill.id.toString()))
        .slice(0, 9);

        limitedSkills.forEach(skill => {
          const skillButton = createSkillButton(skill);
          skillsContainer.appendChild(skillButton);
        });

        const searchInput = document.getElementById('skill_search');
        searchInput.addEventListener('input', () => filterSkills(globalSkills));
      })
      .catch(error => {
        console.error('Error fetching skills:', error);
      });
  }

function filterSkills(allSkills) {
    const searchInput = document.getElementById('skill_search').value.toLowerCase();
    const skillsContainer = document.getElementById('skills');
    const selectedSkillsContainer = document.getElementById('selected_skills');
    
    // currently selected skill IDs
    const selectedSkillIds = Array.from(
        selectedSkillsContainer.querySelectorAll('button')
    ).map(btn => btn.dataset.skillId);
    
    // skills based on search input
    const filteredSkills = allSkills.filter(skill => 
        skill.name.toLowerCase().includes(searchInput) &&
        !selectedSkillIds.includes(skill.id.toString())
    );
    
    // clear and repopulate skills container
    skillsContainer.innerHTML = ''; 
    const limitedSkills = filteredSkills.slice(0, 9);
    
    limitedSkills.forEach(skill => {
        const skillButton = createSkillButton(skill);
        skillsContainer.appendChild(skillButton);
    });
}

  
function addSelectedSkill(skill) {
    const selectedSkillsContainer = document.getElementById('selected_skills');
    const selectedSkillButton = createSelectedSkillButton(skill);
    selectedSkillsContainer.appendChild(selectedSkillButton);

    const searchInput = document.getElementById('skill_search').value.toLowerCase();
    if (searchInput) {
        filterSkills(globalSkills);
    } else {
        const skillsContainer = document.getElementById('skills');
        const skillButton = skillsContainer.querySelector(`button[data-skill-id="${skill.id}"]`);
        if (skillButton) {
            skillButton.remove();
        }
    }
}

function removeSelectedSkill(button) {
    const skillId = button.dataset.skillId;
    const skillName = button.textContent.replace(/×$/, '').trim();
    button.remove();

    const searchInput = document.getElementById('skill_search').value.toLowerCase();
    if (searchInput) {
        filterSkills(globalSkills);
    } else {
        const skillsContainer = document.getElementById('skills');
        const skillButton = createSkillButton({ id: skillId, name: skillName });
        skillsContainer.appendChild(skillButton);
    }
}

// ================================ Availability Implementation ===================================================================

// Function to compress time slots
function compressTimeSlots(slots) {
    if (slots.length === 0) return '';
    
    const compressedSlots = [];
    let start = slots[0];
    let prevEndHour = parseInt(slots[0].split('-')[1]);

    for (let i = 1; i <= slots.length; i++) {
        const currentSlot = slots[i];
        const currentStartHour = currentSlot ? parseInt(currentSlot.split('-')[0]) : null;

        // If not consecutive or end of array, compress the previous group
        if (!currentSlot || currentStartHour !== prevEndHour) {
            const startTime = start.split('-')[0];
            const endTime = slots[i - 1].split('-')[1];

            // Get AM/PM for both sides of the range
            const startAmPm = startTime.slice(-2);
            const endAmPm = endTime.slice(-2);

            // Remove AM/PM from the hours to avoid duplication
            const startHour = startTime.slice(0, -2);
            const endHour = endTime.slice(0, -2);

            // Adjust times to ensure AM/PM is on both sides of the dash
            compressedSlots.push(`${startHour}${startAmPm}-${endHour}${endAmPm}`);
            
            // Reset for next group
            if (currentSlot) {
                start = currentSlot;
                prevEndHour = parseInt(currentSlot.split('-')[1]);
            }
        } else {
            prevEndHour = parseInt(currentSlot.split('-')[1]);
        }
    }
    
    return compressedSlots.join(', ');
}

function generateTimeSlots(period) {
    const slots = period === 'AM' 
        ? ['12-1AM', '1-2AM', '2-3AM', '3-4AM', '4-5AM', '5-6AM', '6-7AM', '7-8AM', '8-9AM', '9-10AM', '10-11AM', '11-12PM']
        : ['12-1PM', '1-2PM', '2-3PM', '3-4PM', '4-5PM', '5-6PM', '6-7PM', '7-8PM', '8-9PM', '9-10PM', '10-11PM', '11-12AM'];
    
    return slots.map(slot => `
        <button type="button" class="time-slot" data-slot="${slot}">
            ${slot}
        </button>
    `).join('');
}

function generateDaySelectionHTML(day) {
    return `
        <div class="day-selection" data-day="${day}">
            <div class="day-checkbox-container">
                <div class="day-checkbox">
                    <input type="checkbox" id="day-${day}" class="hidden-checkbox">
                    <label for="day-${day}" class="custom-checkbox"></label>
                    <span class="day-label">${day}</span>
                    <span class="selected-times"></span>
                </div>
                <div class="dropdown-icon-container">
                    <span class="dropdown-icon"></span>
                </div>
            </div>
            <div class="time-slots hidden">
                <div class="time-section">AM</div>
                <div class="am-slots">
                    ${generateTimeSlots('AM')}
                </div>
                <div class="time-section">PM</div>
                <div class="pm-slots">
                    ${generateTimeSlots('PM')}
                </div>
            </div>
        </div>
    `;
}

function updateSelectedTimesDisplay(dayContainer) {
    const selectedSlots = dayContainer.querySelectorAll('.time-slot.selected');
    const selectedTimesSpan = dayContainer.querySelector('.selected-times');
    const checkbox = dayContainer.querySelector('.hidden-checkbox');

    if (checkbox.checked) {
        if (selectedSlots.length > 0) {
            const selectedTimes = Array.from(selectedSlots)
                .map(slot => slot.dataset.slot);
            selectedTimesSpan.textContent = `(${compressTimeSlots(selectedTimes)})`;
        } else {
            selectedTimesSpan.textContent = '';
        }
    } else {
        selectedTimesSpan.textContent = '';
    }
}

function initializeAvailabilitySection() {
    const daysContainer = document.querySelector('.days-container');
    const continueBtn = document.getElementById('continue-btn');
    
    daysContainer.addEventListener('click', (e) => {
        const dayCheckbox = e.target.closest('.day-checkbox .hidden-checkbox, .day-checkbox .custom-checkbox');
        const dropdownIcon = e.target.closest('.dropdown-icon');
        const dayLabel = e.target.closest('.day-label');
        
        // Handle checkbox click
        if (dayCheckbox) {
            const dayContainer = dayCheckbox.closest('.day-selection');
            const checkbox = dayContainer.querySelector('.hidden-checkbox');
            const timeSlots = dayContainer.querySelector('.time-slots');
            const dropdownIcon = dayContainer.querySelector('.dropdown-icon');

            checkbox.checked = !checkbox.checked;

            // Open or close based on checkbox state
            if (checkbox.checked) {
                timeSlots.classList.remove('hidden');
                dropdownIcon.style.transform = 'rotate(225deg)';
            } else {
                timeSlots.classList.add('hidden');
                dropdownIcon.style.transform = 'rotate(45deg)';
            }

            updateSelectedTimesDisplay(dayContainer);
            
        }
        // Handle dropdown icon click
        else if (dropdownIcon) {
            const dayContainer = dropdownIcon.closest('.day-selection');
            const checkbox = dayContainer.querySelector('.hidden-checkbox');
            const timeSlots = dayContainer.querySelector('.time-slots');
    
            // Only toggle if already checked
            if (checkbox.checked) {
                timeSlots.classList.toggle('hidden');
                dropdownIcon.style.transform = timeSlots.classList.contains('hidden') 
                    ? 'rotate(45deg)' 
                    : 'rotate(225deg)';
            }
        }
        
        // Time slot selection
        const timeSlot = e.target.closest('.time-slot');
        if (timeSlot) {
            const dayContainer = timeSlot.closest('.day-selection');
            const checkbox = dayContainer.querySelector('.hidden-checkbox');
    
            if (checkbox.checked) {
                timeSlot.classList.toggle('selected');
                updateSelectedTimesDisplay(dayContainer);
            }
        }
    });    
}

function collectAvailabilityData4A() {
    const availabilityData = [];
    const dayContainers = document.querySelectorAll('.day-selection');

    dayContainers.forEach(dayContainer => {
        const checkbox = dayContainer.querySelector('.hidden-checkbox');

        if (checkbox.checked) {
            const dayName = dayContainer.querySelector('.day-label').textContent;
            const selectedTimeSlots = dayContainer.querySelectorAll('.time-slot.selected');

            if (selectedTimeSlots.length > 0) {
                selectedTimeSlots.forEach(timeSlot => {
                    const slot = timeSlot.dataset.slot;
                    
                    availabilityData.push({
                        day_of_week: dayName,
                        timeslot: slot
                    });
                });
            }
        }
    });

    return availabilityData;
}

function collectAvailabilityData4B() {
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;

    return [{
        startDate: startDate,
        endDate: endDate
    }];
}