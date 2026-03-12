document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chatMessages');
    const chatForm = document.getElementById('chatForm');
    const messageInput = document.getElementById('messageInput');
    const typingIndicator = document.getElementById('typingIndicator');
  
    // ✅ SHOW MODAL on page load
    $('#loginModal').modal('show');
  
    // ✅ HANDLE login submit
    $('#loginForm').on('submit', function (e) {
      e.preventDefault();
      const username = $('#username').val().trim();
      const password = $('#password').val().trim();
    
      if (username && password) {
        $('#loginModal').modal('hide');
        console.log("Logged in as:", username);
      } else {
        alert("Please enter both username and password.");
      }
    });
    
  
    // ✅ Chat Form Submit
    $('#chatForm').on('submit', function (e) {
      e.preventDefault();
      const message = $('#messageInput').val().trim();
      if (!message) return;
  
      addMessage(message, true);
      $('#messageInput').val('');
      showTypingIndicator();
  
      // Simulated bot reply
      setTimeout(() => {
        hideTypingIndicator();
        addMessage("🤖 I'm still learning. Please connect me to a backend.");
      }, 1000);
    });
  $(document).ready(function () {
    $('#chatForm').on('submit', function (e) {
      e.preventDefault();
  
      const message = $('#messageInput').val().trim();
      if (!message) return;
  
      addMessage(message, true);
      $('#messageInput').val('');
      showTypingIndicator();
  
      $.ajax({
        url: 'http://localhost:8001/api/v1/chat', 
        method: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({ message: message }),
        success: function (data) {
          hideTypingIndicator();
          addMessage(data.response);
        },
        error: function (xhr, status, error) {
          hideTypingIndicator();
          addMessage("⚠️ API Error: " + error);
        }
      });
    });
  
    function addMessage(message, isUser = false) {
      const messageDiv = $('<div>')
        .addClass('message')
        .addClass(isUser ? 'user-message' : 'bot-message')
        .text(message);
      $('#typingIndicator').before(messageDiv);
      $('#chatMessages').scrollTop($('#chatMessages')[0].scrollHeight);
    }
  
    function showTypingIndicator() {
      $('#typingIndicator').show();
    }
  
    function hideTypingIndicator() {
      $('#typingIndicator').hide();
    }
  });
  
    
  
});