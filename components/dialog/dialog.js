(function () {
  var S = window.Singularity;
  S.dialog = {
    open: function (id, opener) { return S.modal.open(id, opener); },
    close: function (id) { return S.modal.close(id); }
  };
})();
