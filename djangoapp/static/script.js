
document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("bookingForm");

    if (!form) {
        return;
    }

    form.addEventListener("submit", function (event) {

        const nameField = document.getElementById("id_customer_name");
        const phoneField = document.getElementById("id_phone");
        const pickupField = document.getElementById("id_pickup_date");
        const returnField = document.getElementById("id_return_date");

        if (!nameField || !phoneField || !pickupField || !returnField) {
            console.error("One or more booking form fields could not be found.");
            return;
        }

        const name = nameField.value.trim();
        const phone = phoneField.value.trim();
        const pickup = pickupField.value;
        const returnDate = returnField.value;

        if (name === "") {
            event.preventDefault();
            alert("Please enter the customer name.");
            nameField.focus();
            return;
        }

        if (!/^[0-9]{10}$/.test(phone)) {
            event.preventDefault();
            alert("Please enter a valid 10-digit phone number.");
            phoneField.focus();
            return;
        }

        if (pickup && returnDate && returnDate <= pickup) {
            event.preventDefault();
            alert("Return date must be after pickup date.");
            returnField.focus();
            return;
        }

        // Valid form: allow normal submission to Django.
    });

});
