function varargout = oes_connect(varargin)
%OES_CONNECT  Run models from the OES web page in this MATLAB, with your own Dynare.
%
%   oes_connect          connects this MATLAB with Open Econometric Systems. Then choose "My MATLAB" under "Solve with"
%                        in the DSGE Model Maker or in the DSGE Lab, and run the model there.
%   oes_connect stop     ends the connection. Closing MATLAB does the same.
%
%   Every run gets its own folder in  <your MATLAB folder>\OES runs  with the Dynare file, the data and all files that Dynare
%   writes. After a run, M_, oo_ and options_ are in the workspace. To stop a run, press Ctrl+C in this window.
%
%   Needs Windows, MATLAB R2018b or newer, and Dynare 6 or 7. The connection is open only on this computer, and only
%   https://tuhingm.github.io can use it. Files with commands that reach the system, files or the internet are refused.
%
%   Designed and implemented by Dr Tuhin Al Mamun.    https://tuhingm.github.io/almamun/oes/model-maker.html
%   Copyright (c) 2026 Tuhin G. M. Al Mamun. All rights reserved.

if nargin == 0, turn_on(); return; end
switch varargin{1}
  case 'stop',  stop_all(true);
  case 'pulse', pulse(varargin{2:end});         % called by the wait bars of Dynare during a run
  otherwise, error('oes_connect:use', 'Use "oes_connect" or "oes_connect stop".');
end
end

% ------------------------------------------------------------------------------------------------ connection
function turn_on()
if ~ispc, error('oes_connect:windows', 'OES Connect works on Windows. On another computer, download the folder of the model and run it with Dynare.'); end
stop_all(false);
d = find_dynare();
NET.addAssembly('System');
S = struct('port', 8765, 'version', '1.0', 'dynare', d, 'jobs', {{}}, 'active', 0, 'share', [], 'text', '', 'stopping', false);
S.listener = System.Net.HttpListener();
S.listener.Prefixes.Add(sprintf('http://localhost:%d/', S.port));
try
  S.listener.Start();
catch
  error('oes_connect:port', 'Port %d is in use. Another MATLAB is probably connected: type "oes_connect stop" there, or close it.', S.port);
end
S.task = S.listener.GetContextAsync();
S.timer = timer('Name', 'oes_connect', 'ExecutionMode', 'fixedSpacing', 'Period', 0.1, 'BusyMode', 'drop', 'ObjectVisibility', 'off', ...
  'TimerFcn', @(~, ~) tick(), 'StopFcn', @(~, ~) again());
setappdata(0, 'oes_connect', S);
start(S.timer);
fprintf('\nOES Connect is on: MATLAB R%s with Dynare %s.\n', version('-release'), d);
fprintf('Open the <a href="https://tuhingm.github.io/almamun/oes/model-maker.html">DSGE Model Maker</a>, choose "My MATLAB" under "Solve with", and run your model.\n');
fprintf('Keep this window open. To end the connection, type: oes_connect stop\n\n');
end

function stop_all(say)
S = getappdata(0, 'oes_connect');
if isempty(S)
  if say, fprintf('OES Connect is not on.\n'); end
  return
end
rmappdata(0, 'oes_connect');
try, S.listener.Close(); catch, end
try, stop(S.timer); delete(S.timer); catch, end
if say, fprintf('OES Connect is off.\n'); end
end

function again()                      % Ctrl+C or an error stops a timer: go on while the connection is on
S = getappdata(0, 'oes_connect');
if isempty(S), return; end
t = timer('Name', 'oes_connect', 'ExecutionMode', 'fixedSpacing', 'StartDelay', 0.2, 'Period', 0.1, 'BusyMode', 'drop', 'ObjectVisibility', 'off', ...
  'TimerFcn', @(~, ~) tick(), 'StopFcn', @(~, ~) again());
S.timer = t; setappdata(0, 'oes_connect', S); start(t);
end

function v = find_dynare()
if isempty(which('dynare'))
  f = [dir('C:\dynare\*'); dir('C:\Program Files\dynare\*')]; best = 0; at = '';
  for k = 1:numel(f)
    p = fullfile(f(k).folder, f(k).name, 'matlab'); n = sscanf(f(k).name, '%d.%d');
    if ~isempty(regexp(f(k).name, '^\d+\.\d+$', 'once')) && exist(fullfile(p, 'dynare.m'), 'file')
      if n(1) + n(2) / 100 > best, best = n(1) + n(2) / 100; at = p; end
    end
  end
  if isempty(at)
    error('oes_connect:dynare', 'Dynare was not found. Install it from https://www.dynare.org, then add its folder: addpath(''C:\\dynare\\6.0\\matlab'')');
  end
  addpath(at); fprintf('Dynare was found in %s and added for this session.\n', at);
end
v = regexp(dynare_version(), '^[\d.]+(-unstable)?', 'match', 'once');
if sscanf(v, '%d', 1) < 6, error('oes_connect:old', 'Dynare %s is too old. OES Connect needs Dynare 6 or 7.', v); end
end

function tick()
S = getappdata(0, 'oes_connect');
if isempty(S), return; end
if S.active                            % the run before did not come to its end: Ctrl+C
  finish_job(S.active, struct('ok', false, 'error', 'The run was stopped in MATLAB.'), '');
end
answer_all();
S = getappdata(0, 'oes_connect');
if isempty(S), return; end
k = find(cellfun(@(j) strcmp(j.state, 'waiting'), S.jobs), 1);
if ~isempty(k), run_job(k); end
end

function pulse(share, text)            % Dynare reports how far it is: tell the page, and stop when the page asks for it
S = getappdata(0, 'oes_connect');
if isempty(S) || ~S.active, return; end
if nargin, S.share = share; end
if nargin > 1, S.text = text; end
setappdata(0, 'oes_connect', S);
answer_all();
S = getappdata(0, 'oes_connect');
if ~isempty(S) && S.stopping, error('oes_connect:stopped', 'You stopped the run.'); end
end

function answer_all()
for n = 1:50
  S = getappdata(0, 'oes_connect');
  if isempty(S) || ~S.task.IsCompleted, return; end
  try
    ctx = S.task.Result;
  catch
    ctx = [];
  end
  S.task = S.listener.GetContextAsync(); setappdata(0, 'oes_connect', S);
  if ~isempty(ctx)
    try
      answer(ctx);
    catch e
      fprintf('OES Connect could not answer the page: %s\n', e.message);
      try, ctx.Response.Abort(); catch, end
    end
  end
end
end

function answer(ctx)
q = ctx.Request; r = ctx.Response; site = 'https://tuhingm.github.io';
from = char(q.Headers.Item('Origin')); way = char(q.HttpMethod); at = char(q.Url.AbsolutePath);
r.AddHeader('Vary', 'Origin'); r.AddHeader('Cache-Control', 'no-store');
if ~strcmp(from, site), reply(r, 403, struct('detail', 'OES Connect answers only to https://tuhingm.github.io.')); return; end
r.AddHeader('Access-Control-Allow-Origin', site);
if strcmp(way, 'OPTIONS')
  r.AddHeader('Access-Control-Allow-Methods', 'GET, POST'); r.AddHeader('Access-Control-Allow-Headers', 'Content-Type');
  r.AddHeader('Access-Control-Allow-Private-Network', 'true'); r.AddHeader('Access-Control-Max-Age', '600');
  r.StatusCode = 204; r.Close(); return
end
S = getappdata(0, 'oes_connect'); part = regexp(at, '^/jobs/(\w+)(/stop)?$', 'tokens', 'once');
if strcmp(way, 'GET') && strcmp(at, '/health')
  reply(r, 200, struct('service', 'oes-connect', 'version', S.version, 'dynare', S.dynare, 'matlab', ['R' version('-release')], 'jobs', true, 'busy', S.active > 0));
elseif strcmp(way, 'POST') && strcmp(at, '/jobs')
  if q.ContentLength64 > 2e7, reply(r, 413, struct('detail', 'The model and the data are too large.')); return; end
  reader = System.IO.StreamReader(q.InputStream, System.Text.Encoding.UTF8); body = jsondecode(char(reader.ReadToEnd())); reader.Close();
  why = refuse(body);
  if ~isempty(why), reply(r, 422, struct('detail', why)); return; end
  j = struct('id', new_id(), 'state', 'waiting', 'mod', body.mod, 'name', 'model', 'data', [], 'result', [], 'log', '', 'folder', '', 'begun', [], 'seconds', 0);
  if isfield(body, 'name') && ischar(body.name), j.name = body.name; end
  if isfield(body, 'data') && isstruct(body.data), j.data = body.data; end
  done = find(cellfun(@(x) strcmp(x.state, 'done'), S.jobs));
  for k = done(1:max(0, numel(done) - 5)), S.jobs{k}.result = []; S.jobs{k}.state = 'old'; end
  S.jobs{end + 1} = j; setappdata(0, 'oes_connect', S); reply(r, 200, struct('id', j.id, 'state', 'waiting'));
elseif ~isempty(part)
  k = find(cellfun(@(j) strcmp(j.id, part{1}) && ~strcmp(j.state, 'old'), S.jobs), 1);
  if isempty(k), reply(r, 404, struct('detail', 'MATLAB does not know this run.')); return; end
  j = S.jobs{k}; stop = numel(part) > 1 && ~isempty(part{2});
  if stop && strcmp(way, 'POST')
    if strcmp(j.state, 'waiting'), S.jobs{k}.state = 'old'; elseif S.active == k, S.stopping = true; end
    setappdata(0, 'oes_connect', S); reply(r, 200, struct('id', j.id, 'state', 'stopped')); return
  end
  out = struct('id', j.id, 'state', j.state);
  if strcmp(j.state, 'running'), out.seconds = round(toc(j.begun)); out.text = S.text; out.share = S.share; end
  if strcmp(j.state, 'done'), out.seconds = round(j.seconds); out.raw = j.result; out.log = j.log; out.folder = j.folder; end
  reply(r, 200, out);
else
  reply(r, 404, struct('detail', 'Not found.'));
end
end

function reply(r, code, x)
b = unicode2native(jsonencode(x), 'UTF-8'); r.StatusCode = code; r.ContentType = 'application/json; charset=utf-8'; r.ContentLength64 = numel(b);
r.OutputStream.Write(NET.convertArray(b, 'System.Byte'), 0, numel(b)); r.OutputStream.Close();
end

function s = new_id()
s = strrep(char(System.Guid.NewGuid().ToString('N')), '-', '');
end

function why = refuse(b)
why = '';
if ~isstruct(b) || ~isfield(b, 'mod') || ~ischar(b.mod) || isempty(regexp(b.mod, '\<model\>', 'once')), why = 'No model block found.'; return; end
words = ['system unix dos shell_cmd popen exec eval evalin evalc feval assignin builtin str2func inline cellfun arrayfun structfun fopen fwrite fileread textread textscan importdata ' ...
  'delete unlink rmdir mkdir movefile copyfile chdir tempdir tempname urlread urlwrite webread webwrite websave web ftp tcpclient tcpserver save load dlmwrite dlmread csvwrite csvread ' ...
  'writematrix readmatrix writetable readtable writecell readcell fprintf_file getenv setenv exit quit java javaObject javaMethod javaaddpath NET actxserver pyrun pyrunfile pyenv addpath rmpath restoredefaultpath savepath ' ...
  'mex loadlibrary calllib run timer parfeval batch open winopen setappdata getappdata oes_connect'];
w = regexp(b.mod, ['\<(' strrep(words, ' ', '|') ')\>'], 'match', 'once');
if isempty(w), w = regexp(b.mod, '^\s*!|@#\s*include|\<py\s*\.', 'match', 'once', 'lineanchors'); end
if ~isempty(w), why = sprintf('OES Connect does not run files with ''%s'' (no commands for the system, files or the internet). Rename it if it is a variable, or run the file in MATLAB yourself.', strtrim(w)); return; end
if isfield(b, 'data') && isstruct(b.data)
  f = fieldnames(b.data); n = cellfun(@(k) numel(b.data.(k)), f);
  if any(n ~= n(1)) || any(~structfun(@isnumeric, b.data)), why = 'The data need series of the same length.'; end
end
end

% ------------------------------------------------------------------------------------------------ one run
function run_job(k)
S = getappdata(0, 'oes_connect'); j = S.jobs{k};
root = userpath; if isempty(root), root = pwd; end
name = regexprep(j.name, '[^A-Za-z0-9]+', '_'); name = regexprep(name(1:min(end, 40)), '^_|_$', ''); if isempty(name), name = 'model'; end
folder = fullfile(root, 'OES runs', [char(datetime('now', 'Format', 'yyyy-MM-dd_HHmmss')) '_' name]); mkdir(folder);
write(fullfile(folder, 'model.mod'), j.mod);
if ~isempty(j.data)
  f = fieldnames(j.data); t = '';
  for i = 1:numel(f), t = [t, f{i}, ' = [', strtrim(sprintf('%.17g ', j.data.(f{i}))), ']'';', newline]; end %#ok<AGROW>
  write(fullfile(folder, 'oesdata.m'), t);
end
write(fullfile(folder, 'dyn_waitbar.m'), sprintf('function h = dyn_waitbar(x, varargin)\n%% The progress goes to the OES page.\nt = ''''; if nargin > 2 && ischar(varargin{2}), t = varargin{2}; elseif nargin > 1 && ischar(varargin{1}), t = varargin{1}; end\npersistent w\nif isempty(w) || ~isgraphics(w), w = figure(''Visible'', ''off'', ''IntegerHandle'', ''off'', ''HandleVisibility'', ''off''); end\nh = w; oes_connect(''pulse'', x(1), t);\nend\n'));
write(fullfile(folder, 'dyn_waitbar_close.m'), sprintf('function dyn_waitbar_close(h, varargin)\nif nargin && isgraphics(h, ''figure''), delete(h); end\nend\n'));
mkdir(fullfile(folder, '+wait_bar'));
write(fullfile(folder, '+wait_bar', 'run.m'), fileread_of('dyn_waitbar', folder));
write(fullfile(folder, '+wait_bar', 'close.m'), sprintf('function close(h, varargin)\nif nargin && isgraphics(h, ''figure''), delete(h); end\nend\n'));
j.folder = folder; j.state = 'running'; j.begun = tic; S.jobs{k} = j; S.active = k; S.share = []; S.text = 'Dynare is working'; S.stopping = false; setappdata(0, 'oes_connect', S);
fprintf('\n--- OES: %s ---\n%s\n', j.name, folder);
before = cd(folder); was = get(0, 'Diary'); if strcmp(was, 'on'), was = get(0, 'DiaryFile'); else, was = ''; end
back = onCleanup(@() leave(before, was)); diary(fullfile(folder, 'dynare_output.txt'));
answer_all();
raw = collect();
diary off
log = ''; try, log = fileread(fullfile(folder, 'dynare_output.txt')); catch, end
raw.matlab = ['R' version('-release')]; raw.dynare = S.dynare;
finish_job(k, raw, log);
S = getappdata(0, 'oes_connect');
if raw.ok, fprintf('\n--- OES: finished in %.0f s. The results are on the page, and in M_, oo_ and options_. ---\n', S.jobs{k}.seconds);
else, fprintf('\n--- OES: the run ended with a message: %s ---\n', raw.error); end
end

function finish_job(k, raw, log)
S = getappdata(0, 'oes_connect'); if isempty(S), return; end
S.jobs{k}.result = raw; S.jobs{k}.log = log(max(1, end - 200000):end); S.jobs{k}.state = 'done'; S.jobs{k}.seconds = toc(S.jobs{k}.begun); S.active = 0; S.stopping = false;
setappdata(0, 'oes_connect', S);
end

function leave(before, was)
diary off; cd(before); if ~isempty(was), diary(was); end
end

function t = fileread_of(name, folder)
t = strrep(fileread(fullfile(folder, [name '.m'])), ['h = ' name '('], 'h = run(');
end

function write(file, text)
f = fopen(file, 'w', 'n', 'UTF-8'); fwrite(f, unicode2native(text, 'UTF-8'), 'uint8'); fclose(f);
end

function out = collect()
% Runs model.mod with Dynare and gathers the results of the run.
global M_ oo_ options_ estim_params_ bayestopt_ dataset_ dataset_info ys0_
state = warning; again = onCleanup(@() warning(state)); warning('off', 'all');
M_ = []; oo_ = []; options_ = []; estim_params_ = []; bayestopt_ = []; dataset_ = []; dataset_info = []; ys0_ = [];
evalin('base', 'clear var_list_ options_cond_fcst_');
out = struct('ok', false);
try
  try
    evalin('base', 'dynare model noclearall nograph nolog nointeractive');
  catch stopped
    if strcmp(stopped.identifier, 'oes_connect:stopped'); rethrow(stopped); end
    done = isstruct(oo_) && isstruct(M_) && ((isfield(oo_, 'irfs') && ~isempty(fieldnames(oo_.irfs))) || (isfield(oo_, 'var') && ~isempty(oo_.var)) || ...
        isfield(oo_, 'deterministic_simulation') || isfield(oo_, 'osr') || (isfield(oo_, 'occbin') && isfield(oo_.occbin, 'simul')));
    if ~done || exist('oesdata.m', 'file'); rethrow(stopped); end      % an estimation that failed is an error
    out.stopped = stopped.message;
  end
  var_list_ = {}; options_cond_fcst_ = [];
  if evalin('base', 'exist(''var_list_'', ''var'')'); var_list_ = evalin('base', 'var_list_'); end
  if evalin('base', 'exist(''options_cond_fcst_'', ''var'')'); options_cond_fcst_ = evalin('base', 'options_cond_fcst_'); end
  estimated = isstruct(estim_params_) && isfield(options_, 'datafile') && ~isempty(options_.datafile);
  est_order = 1; if estimated; est_order = options_.order; end
  if estimated && (~isfield(oo_, 'irfs') || isempty(oo_.irfs) || isempty(fieldnames(oo_.irfs)))
    % the file has no stoch_simul after the estimation: impulse responses and moments at the estimates (Dynare has put them into M_.params)
    try
      if isempty(var_list_); var_list_ = options_.varobs(:); end
      o2 = options_; o2.order = 1; o2.irf = 40; o2.periods = 0; o2.nograph = 1; o2.nodisplay = 1; o2.noprint = 1; o2.hp_filter = 0;
      [~, at_estimates] = stoch_simul(M_, o2, oo_, var_list_);
      for f = {'irfs', 'var', 'autocorr', 'mean', 'dr'}; if isfield(at_estimates, f{1}); oo_.(f{1}) = at_estimates.(f{1}); end; end
      options_.order = 1;
    catch extra
      out.irf_error = extra.message;
    end
  end
  names = cellstr(M_.endo_names);
  out.endo_names = names;
  out.exo_names  = cellstr(M_.exo_names);
  out.param_names = cellstr(M_.param_names);
  out.params = M_.params(:)';
  if isfield(oo_, 'steady_state'); out.steady_state = oo_.steady_state(:)'; end
  if isfield(oo_, 'dr') && isfield(oo_.dr, 'ys') && numel(oo_.dr.ys) == numel(oo_.steady_state) && all(oo_.steady_state == 0); out.steady_state = oo_.dr.ys(:)'; end   % a file without 'steady'
  % a model with many different households (Dynare 7): their distribution and choices in the steady state
  if isfield(oo_, 'heterogeneity') && isstruct(oo_.heterogeneity) && isfield(oo_.heterogeneity, 'steady_state') && isfield(oo_.heterogeneity.steady_state, 'd')
    s = oo_.heterogeneity.steady_state; H = M_.heterogeneity(1); h = struct(); n0 = H.orig_endo_nbr; g = zeros(1, numel(names));
    for k = 1:numel(names); if isfield(s.agg, names{k}); g(k) = s.agg.(names{k}); end; end; out.steady_state = g;
    order = s.d.order(:)'; hist = s.d.hist; total = sum(hist(:)); h.states = {}; h.names = H.endo_names(1:n0); h.labels = H.endo_names_long(1:n0); h.shocks = {};
    for k = 1:numel(order)
      m = hist; for j = 1:numel(order); if j ~= k; m = sum(m, j); end; end; m = m(:)' / total;
      if isfield(s.d.grids, order{k}); h.states{end + 1} = struct('name', order{k}, 'grid', s.d.grids.(order{k})(:)', 'share', m); else; h.shocks{end + 1} = struct('name', order{k}, 'grid', s.shocks.grids.(order{k})(:)', 'share', m); end
    end
    same = true; for k = 1:numel(h.states); q = h.states{k}.name; same = same && isequal(s.pol.grids.(q)(:)', h.states{k}.grid); end
    if same && isequal(s.pol.order(:)', order)
      for k = 1:n0; if isfield(s.pol.values, h.names{k}); v = s.pol.values.(h.names{k}); if isequal(size(v), size(hist)); h.mean(k) = sum(v(:) .* hist(:)) / total; else; h.mean(k) = NaN; end; else; h.mean(k) = NaN; end; end
    end
    if numel(order) == 2 && numel(h.states) == 1
      h.at = s.pol.grids.(h.states{1}.name)(:)'; pol = s.pol.order(:)'; for k = 1:n0; v = s.pol.values.(h.names{k}); if strcmp(pol{1}, h.states{1}.name); v = v'; end; h.choice{k} = v; end
    end
    out.households = h;
  end
  if isfield(oo_, 'dr') && isfield(oo_.dr, 'eigval')
    ev = abs(oo_.dr.eigval(:));
    ev(~isfinite(ev) | ev > 1e10) = -1;           % infinite: JSON has no Inf, and Octave 11 writes numbers above 9e18 wrongly
    out.eig_mod = ev';
    out.n_forward = M_.nsfwrd;
  end
  if isfield(oo_, 'irfs') && ~isempty(fieldnames(oo_.irfs))
    out.irfs = oo_.irfs;
  end
  if isfield(oo_, 'var') && ~isempty(oo_.var)
    out.var = oo_.var;
    if ~isempty(var_list_)
      out.var_names = cellstr(var_list_);
    end
  end
  if isfield(oo_, 'mean') && ~isempty(oo_.mean); out.mean = oo_.mean(:)'; end
  if isfield(oo_, 'dr') && isfield(oo_.dr, 'ghs2') && ~isempty(oo_.dr.ghs2) && isfield(options_, 'order') && options_.order == 2 && M_.endo_nbr <= 150
    out.ghs2 = oo_.dr.ghs2(oo_.dr.inv_order_var)'; out.order = 2;
  end
  if isfield(M_, 'Sigma_e') && ~isempty(M_.Sigma_e); out.shock_std = sqrt(max(diag(M_.Sigma_e), 0))'; end
  if isfield(oo_, 'conditional_forecast') && isfield(oo_.conditional_forecast, 'cond')
    q = oo_.conditional_forecast; out.cond.mean = q.cond.Mean; out.cond.ci = q.cond.ci; out.cond.without = q.uncond.Mean; out.cond.shocks = q.controlled_exo_variables.Mean;
    out.cond.fixed = names(oo_.dr.order_var(q.controlled_variables(:)));
    if isstruct(options_cond_fcst_) && isfield(options_cond_fcst_, 'conditional_forecast') && isfield(options_cond_fcst_.conditional_forecast, 'conf_sig'); out.cond.conf = options_cond_fcst_.conditional_forecast.conf_sig; end
    out.cond.sd = sqrt(diag(M_.Sigma_e))';
  end
  if isfield(oo_, 'planner_objective_value') && isstruct(oo_.planner_objective_value) && isfield(oo_.planner_objective_value, 'conditional') && isstruct(oo_.planner_objective_value.conditional)
    pv = oo_.planner_objective_value;
    out.welfare = [pv.unconditional, pv.conditional.steady_initial_multiplier, pv.conditional.zero_initial_multiplier];
  end
  if ~isfield(out, 'welfare') && isfield(oo_, 'planner_objective_value') && isfield(oo_.planner_objective_value, 'conditional') && isscalar(oo_.planner_objective_value.conditional) && isnumeric(oo_.planner_objective_value.conditional)
    pv = oo_.planner_objective_value; out.welfare = [pv.unconditional, pv.conditional, pv.conditional];      % without commitment, as Dynare 7 gives it
  end
  if isfield(oo_, 'autocorr') && ~isempty(oo_.autocorr)
    ac = zeros(size(oo_.autocorr{1},1), numel(oo_.autocorr));
    for j = 1:numel(oo_.autocorr); ac(:,j) = diag(oo_.autocorr{j}); end
    out.autocorr = ac;
  end
  % the same first-order solution, HP-filtered (1600): moments for the comparison with data, and variance shares
  if isfield(oo_, 'dr') && isfield(oo_.dr, 'ghx') && ~isempty(oo_.dr.ghx) && isfield(options_, 'order') && options_.order == 1
    try
      o2 = options_; o2.hp_filter = 1600; o2.ar = 1; o2.bandpass.indicator = 0;
      if ~isempty(var_list_); shown = cellstr(var_list_); else; shown = names; end
      list = names; if numel(names) > 80; list = shown; end
      if numel(list) <= 80
        [~, iv] = ismember(list, names);
        g = th_autocovariances(oo_.dr, iv(:), M_, o2, 1);
        out.hp_names = list; out.hp_var = g{1}; out.hp_auto = diag(g{2})';
      end
      S = M_.Sigma_e;
      if M_.exo_nbr > 1 && isequal(S, diag(diag(S))) && numel(shown) <= 80
        [~, iv] = ismember(shown, names);
        % Dynare solves the system once more for every shock; one solution for each frequency gives all shares
        d = oo_.dr; z = M_.nstatic + (1:M_.nspred); A = d.ghx(z, :); B = d.ghu(z, :); at = d.inv_order_var(iv); n = 512; W = zeros(numel(iv), M_.exo_nbr);
        for f = 1:n / 2
          w = 2 * pi * f / n; h = 4 * 1600 * (1 - cos(w)) ^ 2; h = h / (1 + h);
          x = d.ghx(at, :) * ((eye(size(A, 1)) * exp(1i * w) - A) \ B) + d.ghu(at, :);
          W = W + (2 - (f == n / 2)) * h ^ 2 * abs(x) .^ 2 .* diag(S)';
        end
        t = sum(W, 2); t(t < 1e-20) = Inf; out.vd_names = shown; out.vd = W ./ t;
      end
      out.loglinear = logical(options_.loglinear);
    catch extra
      out.extra_error = extra.message;
    end
  end
  % perfect-foresight simulation: levels, from the state before the first period to the terminal steady state
  if isfield(oo_, 'deterministic_simulation') && isfield(oo_, 'endo_simul') && ~isempty(oo_.endo_simul)
    n0 = M_.orig_endo_nbr; d = struct(); d.y = oo_.endo_simul(1:n0, :); d.x = oo_.exo_simul'; d.solved = logical(oo_.deterministic_simulation.status);
    d.lag = M_.maximum_lag; d.lead = M_.maximum_lead; d.last = oo_.steady_state(1:n0)'; d.first = d.last;
    if isfield(oo_, 'initial_steady_state') && ~isempty(oo_.initial_steady_state); d.first = oo_.initial_steady_state(1:n0)'; end
    if ~isempty(ys0_); d.first = ys0_(1:n0)'; end
    if d.lag; q = M_.lead_lag_incidence(M_.maximum_endo_lag, 1:n0) == 0; if any(q) && M_.maximum_endo_lag; d.y(q, 1) = d.first(q)'; end; end    % not a state: histval leaves a zero there
    out.deterministic = d;
  end
  % occasionally binding constraints: piecewise and linear paths in levels, and the periods in which each constraint binds
  if isfield(oo_, 'occbin') && isfield(oo_.occbin, 'simul') && isfield(oo_.occbin.simul, 'piecewise') && ~isempty(oo_.occbin.simul.piecewise)
    o = oo_.occbin.simul; b = struct(); k = 1:M_.orig_endo_nbr; ss = oo_.occbin.simul.ys(:)';
    b.y = o.piecewise(:, k)'; b.linear = o.linear(:, k)'; b.first = ss(k); b.names = regexprep(cellstr(M_.param_names(M_.occbin.pswitch)), '^occbin_(.*)_bind$', '$1');
    b.x = options_.occbin.simul.SHOCKS'; h = o.regime_history; on = zeros(numel(b.names), size(b.y, 2)); T = numel(h);
    for t = 1:size(on, 2)
      r = h(min(t, T)); at = max(1, t - T + 1);
      for c = 1:numel(b.names)
        if numel(b.names) == 1; g = r.regime; s = r.regimestart; else; g = r.(sprintf('regime%d', c)); s = r.(sprintf('regimestart%d', c)); end
        q = find(s <= at, 1, 'last'); on(c, t) = g(q);
      end
    end
    b.on = on; out.occbin = b;
  end
  if isfield(oo_, 'osr') && isfield(oo_.osr, 'optim_params')
    out.osr_params = oo_.osr.optim_params; out.osr_loss = oo_.osr.objective_function;
  end
  % estimation: priors, posterior mode (or maximum of the likelihood), fit and smoothed shocks
  if isstruct(estim_params_) && isfield(options_, 'datafile') && ~isempty(options_.datafile)
    root = M_.dname;                    % with several samples Dynare gives each one a folder; this is the last
    % a sampler can start without a search for the mode (slice, or mode_compute = 0): then there is no mode to report
    q = struct('xparam1', nan(numel(bayestopt_.name), 1)); if exist([root '/Output/model_mode.mat'], 'file'); q = load([root '/Output/model_mode.mat']); end; e = struct(); b = bayestopt_; e.names = cellstr(char(b.name)); np = numel(e.names);
    e.mode = q.xparam1(:)'; e.std = nan(1, np); if isfield(q, 'hh') && ~isempty(q.hh); e.std = sqrt(diag(inv(q.hh)))'; end
    e.shape = b.pshape(:)'; e.p1 = b.p1(:)'; e.p2 = b.p2(:)'; e.kinds = [ones(1, estim_params_.nvx), 2 * ones(1, estim_params_.nvn), 3 * ones(1, estim_params_.ncx), 4 * ones(1, estim_params_.ncn), zeros(1, estim_params_.np)];
    e.corr = estim_params_.corrx; e.exo = cellstr(M_.exo_names);
    if isfield(q, 'fval'); e.fval = q.fval; end
    if isfield(oo_, 'MarginalDensity') && isfield(oo_.MarginalDensity, 'LaplaceApproximation'); e.laplace = oo_.MarginalDensity.LaplaceApproximation; end
    e.observed = cellstr(options_.varobs); e.conf = options_.mh_conf_sig;
    if any(b.pshape)
      e.prior = cell(1, np);
      for k = 1:np; try; [x, f] = draw_prior_density(k, bayestopt_); g = unique(round(linspace(1, numel(x), 120))); e.prior{k} = [reshape(x(g), 1, []); reshape(f(g), 1, [])]; catch; e.prior{k} = []; end; end
    end
    % the posterior draws: Dynare's own moments, intervals and densities, and the convergence of the chains
    if any(b.pshape) && (exist([root '/metropolis/model_mh1_blck1.mat'], 'file') || any(cellfun(@(s) exist([root '/' s], 'dir'), {'hssmc', 'dsmh', 'dime', 'online'})))
      D = {}; c = 1;
      while exist(sprintf([root '/metropolis/model_mh1_blck%d.mat'], c), 'file')
        x = []; k = 1;
        while exist(sprintf([root '/metropolis/model_mh%d_blck%d.mat'], k, c), 'file'); h = load(sprintf([root '/metropolis/model_mh%d_blck%d.mat'], k, c)); x = [x; h.x2]; k = k + 1; end
        D{c} = x; c = c + 1;
      end
      smc = isempty(D);
      if smc
        D = {GetAllPosteriorDraws(options_, root, 'model', 'all')}; options_.mh_drop = 0;
        for f = {'hssmc', 'dsmh'}; if isfield(oo_, 'MarginalDensity') && isfield(oo_.MarginalDensity, f{1}); e.smc = oo_.MarginalDensity.(f{1}); end; end
      end
      n = min(cellfun(@(z) size(z, 1), D)); C = numel(D); first = floor(options_.mh_drop * n); e.draws = n; e.chains = C; e.burn = first;
      keep = []; for c = 1:C; keep = [keep; D{c}(first + 1:n, :)]; end
      for k = 1:np
        [m, md, v, h, ~, dn] = posterior_moments(keep(:, k), options_.mh_conf_sig); e.mean(k) = m; e.median(k) = md; e.sd(k) = sqrt(v); e.low(k) = h(1); e.high(k) = h(2);
        g = unique(round(linspace(1, size(dn, 1), 120))); e.density{k} = dn(g, :)';
        if smc; continue; end
        % split R-hat and effective draws
        H = zeros(floor((n - first) / 2), 0); w = size(H, 1); for c = 1:C; y = D{c}(first + 1:n, k); H = [H, y(1:w), y(end - w + 1:end)]; end
        W = mean(var(H)); V = (w - 1) / w * W + var(mean(H)); e.rhat(k) = sqrt(V / W); z = 2 ^ ceil(log2(2 * w)); f = fft(H - mean(H), z); r = real(ifft(f .* conj(f))); r = r(1:w, :); r = 1 - (W - mean(r, 2) / (w - 1)) / V;
        tau = 1; t = 2; while t + 1 <= w && r(t) + r(t + 1) > 0; tau = tau + 2 * (r(t) + r(t + 1)); t = t + 2; end; e.ess(k) = min(size(H, 2) * w / tau, size(H, 2) * w);
        T = zeros(C, 0); g = unique(round(linspace(1, n, min(n, 250)))); T = zeros(C, numel(g)); for c = 1:C; T(c, :) = D{c}(g, k)'; end; e.trace{k} = T;
      end
      try; h = load([root '/metropolis/model_mh_history_0.mat']); e.acceptance = h.record.AcceptanceRatio(:)'; catch; end
      if isfield(oo_, 'MarginalDensity') && isfield(oo_.MarginalDensity, 'ModifiedHarmonicMean'); e.harmonic = oo_.MarginalDensity.ModifiedHarmonicMean; end
      if isfield(oo_, 'PosteriorIRF') && isfield(oo_.PosteriorIRF, 'dsge') && isfield(oo_.PosteriorIRF.dsge, 'Mean'); h = oo_.PosteriorIRF.dsge; e.irf.mean = h.Mean; e.irf.low = h.HPDinf; e.irf.high = h.HPDsup; end
    end
    if exist([root '/graphs/model_check_plot_data.mat'], 'file')
      h = load([root '/graphs/model_check_plot_data.mat']); h = struct2cell(h.mcheck.cross); e.mode_check = cellfun(@(x) x', h(:)', 'UniformOutput', false);
    end
    for src = {'PointForecast', 'forecast', 'MeanForecast'}
      if isfield(oo_, src{1}) && isfield(oo_.(src{1}), 'Mean') && isfield(oo_.(src{1}), 'HPDinf'); h = oo_.(src{1}); e.forecast.mean = h.Mean; e.forecast.low = h.HPDinf; e.forecast.high = h.HPDsup; break; end
    end
    linear = est_order == 1 && isequal(double(options_.dsge_var), 0);      % the Kalman filter gave the likelihood
    if linear
    % the smoother at the estimates: one-step predictions, shocks and the history of every observed series
    try
      at = 'posterior_mode'; if isfield(e, 'mean'); at = 'posterior_mean'; elseif ~any(b.pshape); at = 'mle_mode'; end
      o2 = options_; o2.smoother = 1; o2.filtered_vars = 1; o2.filter_step_ahead = 1; o2.nk = 1; o2.nograph = 1; o2.nodisplay = 1; o2.no_graph.shock_decomposition = 1; o2.no_graph.plot_shock_decomposition = 1; m2 = M_; s2 = oo_;
      if strcmp(at, 'posterior_mean'); m2 = set_all_parameters(e.mean(:), estim_params_, m2); end
      [s2, m2, o2, b2] = evaluate_smoother(at, e.observed, m2, s2, o2, bayestopt_, estim_params_);
      s2 = shock_decomposition(m2, s2, o2, e.observed, b2, estim_params_);
      e.at = at; e.shocks = s2.SmoothedShocks; z = s2.shock_decomposition; T = size(z, 3);
      for k = 1:numel(e.observed)
        i = find(strcmp(M_.endo_names, e.observed{k})); c = s2.Smoother.Constant.(e.observed{k})(:)'; f = s2.FilteredVariables.(e.observed{k})(:)'; g = zeros(1, T); try; g = s2.Smoother.Trend.(e.observed{k})(:)'; catch; end; e.constant(k) = c(1); e.trend(k, :) = g; e.fitted(k, :) = [c(1) + g(1), f(1:T - 1)]; e.history{k} = squeeze(z(i, 1:M_.exo_nbr + 1, :));
      end
    catch extra
      e.smoother_error = extra.message;
    end
    try
      y = dataset_.data'; if options_.prefilter; y = y + dataset_info.descriptive.mean(:); end
      e.data = y; e.presample = options_.presample; e.lik_init = options_.lik_init;
      x = e.mode(:); if isfield(e, 'mean'); x = e.mean(:); end
      any_value = struct('lb', -Inf(np, 1), 'ub', Inf(np, 1)); o2 = select_qz_criterium_value(options_);
      v = dsge_likelihood(x, dataset_, dataset_info, o2, M_, estim_params_, bayestopt_, any_value, oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
      e.logprior = 0; if any(b.pshape); e.logprior = priordens(x, b.pshape, b.p6, b.p7, b.p3, b.p4); end
      e.loglik = -v - e.logprior;
    catch extra
      e.likelihood_error = extra.message;
    end
    end
    out.estimation = e;
  end
  out.ok = true;
catch err
  out.ok = false;
  out.error = err.message;
  % no unique stable solution is a result, not an error: report the steady state and the eigenvalues
  try
    if isempty(options_.qz_criterium); options_.qz_criterium = 1 + 1e-6; end
    options_.order = 1; oo_.dr = set_state_space(oo_.dr, M_);
    [dr, info] = resol(1, M_, options_, oo_.dr, oo_.steady_state, oo_.exo_steady_state, oo_.exo_det_steady_state);
    ev = abs(dr.eigval(:)); ev(~isfinite(ev) | ev > 1e10) = 1e300;
    if ismember(info(1), [3 4 5]) || sum(abs(ev) > 1 + 1e-6) ~= M_.nsfwrd
      out = struct('ok', true);
      out.endo_names = cellstr(M_.endo_names); out.exo_names = cellstr(M_.exo_names); out.param_names = cellstr(M_.param_names);
      out.params = M_.params(:)'; out.steady_state = oo_.steady_state(:)'; ev(ev == 1e300) = -1; out.eig_mod = ev'; out.n_forward = M_.nsfwrd;
    end
  catch
  end
end
end
