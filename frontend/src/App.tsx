import React, { useEffect, useRef, useState } from 'react';
import * as Blockly from 'blockly/core';
import 'blockly/blocks';
import { registerCoDroneBlocks, toolbox, generatePython, workspaceToCommands } from './codroneBlocks';

registerCoDroneBlocks();

type RunResult = {
  ok: boolean;
  dry_run: boolean;
  logs: string[];
  generated_python: string;
};

export default function App() {
  const blocklyDiv = useRef<HTMLDivElement | null>(null);
  const workspaceRef = useRef<Blockly.WorkspaceSvg | null>(null);
  const [pythonCode, setPythonCode] = useState('');
  const [logs, setLogs] = useState<string[]>([]);
  const [dryRun, setDryRun] = useState(true);

  useEffect(() => {
    if (!blocklyDiv.current || workspaceRef.current) return;

    const workspace = Blockly.inject(blocklyDiv.current, {
      toolbox,
      trashcan: true,
      scrollbars: true,
      grid: { spacing: 20, length: 3, colour: '#ccc', snap: true },
      zoom: { controls: true, wheel: true, startScale: 0.9, maxScale: 1.4, minScale: 0.5 },
    });

    workspaceRef.current = workspace;

    const xmlText = `
      <xml xmlns="https://developers.google.com/blockly/xml">
        <block type="codrone_pair" x="40" y="40">
          <next>
            <block type="codrone_takeoff">
              <next>
                <block type="codrone_hover">
                  <field name="SECONDS">3</field>
                  <next>
                    <block type="codrone_land"></block>
                  </next>
                </block>
              </next>
            </block>
          </next>
        </block>
      </xml>`;
    const xmlDom = Blockly.utils.xml.textToDom(xmlText);
    Blockly.Xml.domToWorkspace(xmlDom, workspace);

    const updateCode = () => setPythonCode(generatePython(workspace));
    workspace.addChangeListener(updateCode);
    updateCode();

    return () => {
      workspace.dispose();
      workspaceRef.current = null;
    };
  }, []);

  async function runProgram() {
    const workspace = workspaceRef.current;
    if (!workspace) return;

    const commands = workspaceToCommands(workspace);
    const payload = { commands, dry_run: dryRun };

    try {
      const apiBase = window.location.port === '5173' ? 'http://127.0.0.1:8000' : '';
      const res = await fetch(`${apiBase}/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error(await res.text());
      const data: RunResult = await res.json();
      setLogs(data.logs);
      setPythonCode(data.generated_python);
    } catch (error) {
      setLogs([`ERROR: ${error instanceof Error ? error.message : String(error)}`]);
    }
  }

  function downloadPython() {
    const blob = new Blob([pythonCode], { type: 'text/x-python' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'codrone_program.py';
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>CoDrone EDU 日本語ブロック教材エディタ</h1>
          <p>日本語ブロックからCoDrone EDU向けPythonコードを生成します。</p>
        </div>
        <div className="toolbar">
          <label className="dry-run">
            <input type="checkbox" checked={dryRun} onChange={(e) => setDryRun(e.target.checked)} />
            シミュレーション実行
          </label>
          <button onClick={runProgram}>実行</button>
          <button onClick={downloadPython}>Python保存</button>
        </div>
      </header>

      <main className="main">
        <section className="blocks" ref={blocklyDiv} />
        <aside className="side">
          <section className="panel">
            <h2>生成Python</h2>
            <pre>{pythonCode}</pre>
          </section>
          <section className="panel">
            <h2>実行ログ</h2>
            <pre>{logs.join('\n')}</pre>
          </section>
        </aside>
      </main>
    </div>
  );
}
