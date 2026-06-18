import * as Blockly from 'blockly/core';
import { pythonGenerator, Order } from 'blockly/python';

export type CoDroneCommand = {
  type: string;
  args?: Record<string, string | number>;
};

export function registerCoDroneBlocks() {
  Blockly.Blocks['codrone_pair'] = {
    init: function () {
      this.appendDummyInput().appendField('CoDrone EDUに接続する');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(210);
      this.setTooltip('drone.pair() を実行します');
    },
  };

  Blockly.Blocks['codrone_takeoff'] = {
    init: function () {
      this.appendDummyInput().appendField('離陸する');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(120);
      this.setTooltip('drone.takeoff() を実行します');
    },
  };

  Blockly.Blocks['codrone_land'] = {
    init: function () {
      this.appendDummyInput().appendField('着陸する');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(120);
      this.setTooltip('drone.land() を実行します');
    },
  };

  Blockly.Blocks['codrone_emergency_stop'] = {
    init: function () {
      this.appendDummyInput().appendField('緊急停止する');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(0);
      this.setTooltip('drone.emergency_stop() を実行します');
    },
  };

  Blockly.Blocks['codrone_hover'] = {
    init: function () {
      this.appendDummyInput()
        .appendField(new Blockly.FieldNumber(3, 1, 30, 1), 'SECONDS')
        .appendField('秒ホバリングする');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(160);
      this.setTooltip('指定秒数ホバリングします');
    },
  };

  Blockly.Blocks['codrone_move_cm'] = {
    init: function () {
      this.appendDummyInput()
        .appendField(new Blockly.FieldDropdown([
          ['前', 'move_forward'],
          ['後ろ', 'move_backward'],
          ['左', 'move_left'],
          ['右', 'move_right'],
        ]), 'DIRECTION')
        .appendField('に')
        .appendField(new Blockly.FieldNumber(50, 10, 500, 10), 'DISTANCE')
        .appendField('cm 進む 速度')
        .appendField(new Blockly.FieldNumber(1, 0.1, 2.0, 0.1), 'SPEED')
        .appendField('m/s');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(230);
      this.setTooltip('距離指定で前後左右に移動します');
    },
  };

  Blockly.Blocks['codrone_turn'] = {
    init: function () {
      this.appendDummyInput()
        .appendField(new Blockly.FieldDropdown([
          ['左', 'turn_left'],
          ['右', 'turn_right'],
        ]), 'DIRECTION')
        .appendField('に')
        .appendField(new Blockly.FieldNumber(90, 1, 180, 1), 'DEGREE')
        .appendField('度回転する');
      this.setPreviousStatement(true, null);
      this.setNextStatement(true, null);
      this.setColour(260);
      this.setTooltip('ジャイロを使って指定角度だけ回転します');
    },
  };

  pythonGenerator.forBlock['codrone_pair'] = () => 'drone.pair()\n';
  pythonGenerator.forBlock['codrone_takeoff'] = () => 'drone.takeoff()\n';
  pythonGenerator.forBlock['codrone_land'] = () => 'drone.land()\n';
  pythonGenerator.forBlock['codrone_emergency_stop'] = () => 'drone.emergency_stop()\n';
  pythonGenerator.forBlock['codrone_hover'] = (block) => {
    const seconds = block.getFieldValue('SECONDS');
    return `drone.hover(${seconds})\n`;
  };
  pythonGenerator.forBlock['codrone_move_cm'] = (block) => {
    const direction = block.getFieldValue('DIRECTION');
    const distance = block.getFieldValue('DISTANCE');
    const speed = block.getFieldValue('SPEED');
    return `drone.${direction}(distance=${distance}, units="cm", speed=${speed})\n`;
  };
  pythonGenerator.forBlock['codrone_turn'] = (block) => {
    const direction = block.getFieldValue('DIRECTION');
    const degree = block.getFieldValue('DEGREE');
    return `drone.${direction}(${degree}, 3)\n`;
  };
}

export function workspaceToCommands(workspace: Blockly.WorkspaceSvg): CoDroneCommand[] {
  const commands: CoDroneCommand[] = [];
  const topBlocks = workspace.getTopBlocks(true);

  for (const top of topBlocks) {
    let block: Blockly.Block | null = top;
    while (block) {
      switch (block.type) {
        case 'codrone_pair':
          commands.push({ type: 'pair' });
          break;
        case 'codrone_takeoff':
          commands.push({ type: 'takeoff' });
          break;
        case 'codrone_land':
          commands.push({ type: 'land' });
          break;
        case 'codrone_emergency_stop':
          commands.push({ type: 'emergency_stop' });
          break;
        case 'codrone_hover':
          commands.push({
            type: 'hover',
            args: { seconds: Number(block.getFieldValue('SECONDS')) },
          });
          break;
        case 'codrone_move_cm':
          commands.push({
            type: block.getFieldValue('DIRECTION'),
            args: {
              distance: Number(block.getFieldValue('DISTANCE')),
              speed: Number(block.getFieldValue('SPEED')),
            },
          });
          break;
        case 'codrone_turn':
          commands.push({
            type: block.getFieldValue('DIRECTION'),
            args: {
              degree: Number(block.getFieldValue('DEGREE')),
              timeout: 3,
            },
          });
          break;
      }
      block = block.getNextBlock();
    }
  }

  return commands;
}

export function generatePython(workspace: Blockly.WorkspaceSvg): string {
  const body = pythonGenerator.workspaceToCode(workspace);
  return `from codrone_edu.drone import *\n\ndrone = Drone()\n${body}drone.close()\n`;
}

export const toolbox = {
  kind: 'categoryToolbox',
  contents: [
    {
      kind: 'category',
      name: '接続',
      colour: '210',
      contents: [{ kind: 'block', type: 'codrone_pair' }],
    },
    {
      kind: 'category',
      name: '基本飛行',
      colour: '120',
      contents: [
        { kind: 'block', type: 'codrone_takeoff' },
        { kind: 'block', type: 'codrone_hover' },
        { kind: 'block', type: 'codrone_land' },
        { kind: 'block', type: 'codrone_emergency_stop' },
      ],
    },
    {
      kind: 'category',
      name: '移動',
      colour: '230',
      contents: [
        { kind: 'block', type: 'codrone_move_cm' },
        { kind: 'block', type: 'codrone_turn' },
      ],
    },
    {
      kind: 'category',
      name: '制御',
      colour: '60',
      contents: [
        { kind: 'block', type: 'controls_repeat_ext' },
        { kind: 'block', type: 'controls_if' },
      ],
    },
    {
      kind: 'category',
      name: '数値',
      colour: '230',
      contents: [{ kind: 'block', type: 'math_number' }],
    },
  ],
};
