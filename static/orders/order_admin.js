(function () {
  function syncWalletWithCustomer() {
    var customerSel = document.getElementById("id_customer");
    var walletSel = document.getElementById("id_wallet");
    if (!customerSel || !walletSel) return;
    // If a wallet is selected for a different customer, clear it
    var current = walletSel.options[walletSel.selectedIndex];
    if (current && current.text && customerSel.options[customerSel.selectedIndex]) {
      var cname = customerSel.options[customerSel.selectedIndex].text.trim();
      if (current.text.indexOf(cname) === -1) {
        walletSel.selectedIndex = 0;
      }
    }
  }
  document.addEventListener("DOMContentLoaded", function () {
    var customerSel = document.getElementById("id_customer");
    var walletSel = document.getElementById("id_wallet");
    if (customerSel) customerSel.addEventListener("change", syncWalletWithCustomer);
    if (walletSel) walletSel.addEventListener("change", syncWalletWithCustomer);
    syncWalletWithCustomer();
  });
})();
