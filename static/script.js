// Функция для сворачивания/разворачивания дерева тем
function toggleTopics() {
    const container = document.getElementById('topics-container');
    const icon = document.getElementById('toggle-icon');
    
    if (container.style.display === 'none') {
        container.style.display = 'block';
        icon.textContent = '−';
    } else {
        container.style.display = 'none';
        icon.textContent = '+';
    }
}

// Функция для сворачивания/разворачивания подтем
function toggleSubtopic(button) {
    const subtopicList = button.parentElement.nextElementSibling;
    
    if (subtopicList.style.display === 'none') {
        subtopicList.style.display = 'block';
        button.textContent = '−';
    } else {
        subtopicList.style.display = 'none';
        button.textContent = '+';
    }
}

// Генерация случайного пароля
function generatePassword() {
    const length = 12;
    const charset = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*";
    let password = "";
    
    for (let i = 0; i < length; i++) {
        password += charset.charAt(Math.floor(Math.random() * charset.length));
    }
    
    document.getElementById('password').value = password;
}

// Переключение видимости пароля
function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    if (input.type === 'password') {
        input.type = 'text';
    } else {
        input.type = 'password';
    }
}

// Предупреждение о несохраненных данных
let formChanged = false;

document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    const inputs = document.querySelectorAll('input, textarea, select');
    
    inputs.forEach(input => {
        input.addEventListener('change', function() {
            formChanged = true;
        });
    });
    
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            formChanged = false;
        });
    });
    
    window.addEventListener('beforeunload', function(e) {
        if (formChanged) {
            e.preventDefault();
            e.returnValue = '';
        }
    });
});