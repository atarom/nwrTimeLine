<h1 align="center">&gt; &gt; nwrTimeLine &gt; &gt;</h1>
<p align="center">Historial y reconstrucción geométrica de elementos OpenStreetMap</p>

## Límites
- La geometría corresponde al instante de la versión del elemento, no a todas las modificaciones indirectas de sus dependencias. Los timestamps con resolución de segundos no permiten conocer el orden exacto de cambios simultáneos.
- Las subrelaciones no se expanden. Las versiones redactadas, miembros ausentes y anillos abiertos pueden producir geometrías incompletas; se muestran con aviso y no se exportan. El ensamblado de anillos por coordenadas en Overpass es aproximado; OSM API utiliza referencias de nodos. No es un validador topológico completo.
- El mapa base muestra datos actuales, no históricos. El modo OSM API puede recuperar geometrías anteriores al archivo histórico de Overpass si sus dependencias están disponibles.
- Los enlaces de consulta guardan tipo, ID, motor, servidor y rango; abrir un enlace rellena el formulario sin iniciar una petición automática.

## Referencias
- [OSM API 0.6](https://wiki.openstreetmap.org/wiki/API_v0.6)
- [OpenStreetMap contributors · ODbL](https://www.openstreetmap.org/copyright)
