document.addEventListener("DOMContentLoaded", function(){
  const origenContainer = document.getElementById("origen-rows");
  const destinoContainer = document.getElementById("destino-rows");
  const addOrigenBtn = document.getElementById("add-origen");
  const addDestinoBtn = document.getElementById("add-destino");
  const form = document.getElementById("policyForm") || document.getElementById("editForm");
  const origenJsonInput = document.getElementById("origen_json");
  const destinoJsonInput = document.getElementById("destino_json");

  function createRow(container, placeholder="Nombre", initial="") {
    const wrapper = document.createElement("div");
    wrapper.className = "input-group mb-2";
    wrapper.innerHTML = `
      <input type="text" class="form-control input-nombre" placeholder="${placeholder}" value="${initial}">
      <button class="btn btn-outline-danger btn-remove" type="button">X</button>
    `;
    const btn = wrapper.querySelector(".btn-remove");
    btn.addEventListener("click", () => wrapper.remove());
    container.appendChild(wrapper);
    return wrapper;
  }

  if(addOrigenBtn){
    addOrigenBtn.addEventListener("click", () => createRow(origenContainer, "Nombre origen"));
  }
  if(addDestinoBtn){
    addDestinoBtn.addEventListener("click", () => createRow(destinoContainer, "Nombre destino"));
  }

  if(origenContainer && origenContainer.children.length === 0){
    createRow(origenContainer, "Nombre origen");
  }
  if(destinoContainer && destinoContainer.children.length === 0){
    createRow(destinoContainer, "Nombre destino");
  }

  if(form){
    form.addEventListener("submit", function(e){
      const origenRows = [];
      if(origenContainer){
        origenContainer.querySelectorAll(".input-nombre").forEach(inp => {
          const val = inp.value.trim();
          if(val) origenRows.push({ nombre: val });
        });
      }
      const destinoRows = [];
      if(destinoContainer){
        destinoContainer.querySelectorAll(".input-nombre").forEach(inp => {
          const val = inp.value.trim();
          if(val) destinoRows.push({ nombre: val });
        });
      }
      if(origenJsonInput) origenJsonInput.value = JSON.stringify(origenRows);
      if(destinoJsonInput) destinoJsonInput.value = JSON.stringify(destinoRows);

      const politica = document.getElementById("politica") ? document.getElementById("politica").value.trim() : null;
      const ftg = document.getElementById("ftg") ? document.getElementById("ftg").value.trim() : null;
      const vdom = document.getElementById("vdom") ? document.getElementById("vdom").value.trim() : null;
      if(politica === '' || ftg === '' || vdom === ''){
        e.preventDefault();
        alert("Complete los campos obligatorios: Política, FTG y VDOM.");
        return false;
      }
    });
  }
});