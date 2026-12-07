<div align="center">

<h1>aclint</h1>

<a href="https://github.com/Tape-Out/xrspec"><img alt="spec" src="https://img.shields.io/badge/spec-v0.3-2E3440?style=flat-square"></a>
<img alt="lang" src="https://img.shields.io/badge/lang-BSV-4C6A92?style=flat-square">
<img alt="bus" src="https://img.shields.io/badge/bus-flat-5E81AC?style=flat-square">
<a href="LICENSE-MIT"><img alt="MIT" src="https://img.shields.io/badge/MIT-5E81AC?style=flat-square"></a>
<a href="LICENSE-APACHE"><img alt="Apache-2.0" src="https://img.shields.io/badge/Apache--2.0-6D8CB5?style=flat-square"></a>
<a href="LICENSE-MULAN"><img alt="MulanPSL-2.0" src="https://img.shields.io/badge/MulanPSL--2.0-8FC6D6?style=flat-square"></a>

<sub>CLINT and ACLINT from one module, with optional mtime pause control and self-discovery IDs.</sub>

</div>

<hr>

<h3>Configuration</h3>

<div align="center">
<table>
<tr><th align="center" valign="middle"><small>Knob</small></th><th align="center" valign="middle"><small>Default</small></th><th align="center" valign="middle"><small>Type / Domain</small></th><th align="center" valign="middle"><small>Description</small></th></tr>
<tr><td align="center" valign="middle"><small><code>harts</code></small></td><td align="center" valign="middle"><small><code>1</code></small></td><td align="center" valign="middle"><small><code>[1, 8]</code></small></td><td align="center" valign="middle"><small>Parameter harts</small></td></tr>
<tr><td align="center" valign="middle"><small><code>profile</code></small></td><td align="center" valign="middle"><small><code>clint</code></small></td><td align="center" valign="middle"><small><code>bool</code></small></td><td align="center" valign="middle"><small>Feature toggle profile</small></td></tr>
<tr><td align="center" valign="middle"><small><code>ssip</code></small></td><td align="center" valign="middle"><small><code>False</code></small></td><td align="center" valign="middle"><small><code>bool</code></small></td><td align="center" valign="middle"><small>Feature toggle ssip</small></td></tr>
<tr><td align="center" valign="middle"><small><code>mtimePause</code></small></td><td align="center" valign="middle"><small><code>False</code></small></td><td align="center" valign="middle"><small><code>bool</code></small></td><td align="center" valign="middle"><small>Feature toggle mtimePause</small></td></tr>
</table>
</div>

<details>
<summary><sub>Register Map</sub></summary>

<br />

<div align="center">
<table>
<tr><th align="center" valign="middle"><small>Offset</small></th><th align="center" valign="middle"><small>Register</small></th><th align="center" valign="middle"><small>Description</small></th></tr>
<tr><td align="center" valign="middle"><small><code>0x000</code></small></td><td align="center" valign="middle"><small><code>msip</code></small></td><td align="center" valign="middle"><small>machine software interrupt pending, one per hart</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0x4000</code></small></td><td align="center" valign="middle"><small><code>mtimecmp</code></small></td><td align="center" valign="middle"><small>machine timer compare, 64 bits, one per hart</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xBFF8</code></small></td><td align="center" valign="middle"><small><code>mtime</code></small></td><td align="center" valign="middle"><small>machine time counter, 64 bits, shared</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xC000</code></small></td><td align="center" valign="middle"><small><code>setssip</code></small></td><td align="center" valign="middle"><small>set supervisor software interrupt, write one to send an edge</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xC100</code></small></td><td align="center" valign="middle"><small><code>mtime_ctrl</code></small></td><td align="center" valign="middle"><small>mtime pause control</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xFFF4</code></small></td><td align="center" valign="middle"><small><code>arch_id</code></small></td><td align="center" valign="middle"><small>architecture identifier</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xFFF8</code></small></td><td align="center" valign="middle"><small><code>cap</code></small></td><td align="center" valign="middle"><small>hardware capability mask</small></td></tr>
<tr><td align="center" valign="middle"><small><code>0xFFFC</code></small></td><td align="center" valign="middle"><small><code>version</code></small></td><td align="center" valign="middle"><small>IP revision identifier</small></td></tr>
</table>
</div>

</details>

<hr>

<h3>Usage</h3>

```console
$ ran lint aclint
$ ran test aclint
$ ran export aclint -f rdl
```

<hr>

<h3>License</h3>

Licensed under [MIT](LICENSE-MIT), [Apache-2.0](LICENSE-APACHE), or [MulanPSL-2.0](LICENSE-MULAN).
