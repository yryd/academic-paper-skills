-- crossref.lua — 图表公式编号与交叉引用（在 citeproc 之前运行）
-- 约定：
--   ![图注](file){#fig-xxx}      → 图 N. 图注
--   : 表注 {#tbl-xxx}            → 表 N. 表注
--   $$ ... $$ {#eq-xxx}          → 公式后追加 (N)
--   正文 @fig-xxx / @tbl-xxx / @eq-xxx → 图 N / 表 N / 式 N
-- 元数据：crossref-lang: zh | en（默认 zh）
-- 许可：MIT

local counts = { fig = 0, tbl = 0, eq = 0 }
local mapping = {}
local LANG = "zh"

local words = {
  zh = { fig = "图", tbl = "表", eq = "式" },
  en = { fig = "Figure", tbl = "Table", eq = "Equation" },
}

local function kind_of(id)
  local k = id:match("^(fig)[%-:]")
  if k then return "fig" end
  k = id:match("^(tbl)[%-:]")
  if k then return "tbl" end
  k = id:match("^(eq)[%-:]")
  if k then return "eq" end
  return nil
end

local function label(kind, n)
  local w = words[LANG] or words.zh
  if kind == "eq" then
    if LANG == "zh" then return w.eq .. "(" .. n .. ")" end
    return w.eq .. " (" .. n .. ")"
  end
  if LANG == "zh" then
    return w[kind] .. " " .. n
  end
  return w[kind] .. " " .. n
end

local function prefix_caption(caption, text)
  if caption == nil then return caption end
  local long = caption.long
  if long == nil or #long == 0 then
    caption.long = { pandoc.Plain({ pandoc.Str(text), pandoc.Space() }) }
    return caption
  end
  local first = long[1]
  if first.t == "Plain" or first.t == "Para" then
    local inlines = pandoc.Inlines({ pandoc.Str(text), pandoc.Space() })
    inlines:extend(first.content)
    first.content = inlines
    long[1] = first
  else
    table.insert(long, 1, pandoc.Plain({ pandoc.Str(text), pandoc.Space() }))
  end
  caption.long = long
  return caption
end

local function register(id, kind)
  if mapping[id] then return mapping[id] end
  counts[kind] = counts[kind] + 1
  mapping[id] = counts[kind]
  return counts[kind]
end

-- 公式：Para 内 Math DisplayMath + Str "{#eq-xxx}"
local function handle_equation(para)
  local content = para.content
  local label_index, id = nil, nil
  for i = #content, 1, -1 do
    local el = content[i]
    if el.t == "Str" then
      local m = el.text:match("^{#([%w%-]+)}$")
      if m and kind_of(m) == "eq" then
        label_index, id = i, m
        break
      end
    end
  end
  if not label_index then return nil end
  local n = register(id, "eq")
  -- 去掉 label 及其前面的空格
  local remove_from = label_index
  if label_index > 1 and content[label_index - 1].t == "Space" then
    remove_from = label_index - 1
  end
  for i = label_index, remove_from, -1 do
    table.remove(content, i)
  end
  table.insert(content, pandoc.Space())
  table.insert(content, pandoc.Str("(" .. n .. ")"))
  para.content = content
  return para
end

-- 中文排版：去掉“见 图 1”这类标签前的空格（两侧都是中文字符时）
local function is_cjk(cp)
  return (cp >= 0x4E00 and cp <= 0x9FFF)
      or (cp >= 0x3400 and cp <= 0x4DBF)
      or (cp >= 0x3000 and cp <= 0x303F)
      or (cp >= 0xFF00 and cp <= 0xFFEF)
end

local function first_cp(s)
  for _, cp in utf8.codes(s) do return cp end
  return nil
end

local function last_cp(s)
  local last
  for _, cp in utf8.codes(s) do last = cp end
  return last
end

local function fix_spaces(inlines)
  local out = pandoc.Inlines({})
  for i, el in ipairs(inlines) do
    local drop = false
    if el.t == "Space" and #out > 0 and i < #inlines then
      local prev, nxt = out[#out], inlines[i + 1]
      if prev.t == "Str" and nxt.t == "Str" then
        local a, b = last_cp(prev.text), first_cp(nxt.text)
        drop = (a and b and is_cjk(a) and is_cjk(b)) or false
      end
    end
    if not drop then out:insert(el) end
  end
  return out
end

function Pandoc(doc)
  if doc.meta["crossref-lang"] then
    LANG = pandoc.utils.stringify(doc.meta["crossref-lang"])
  end

  -- 第一遍：按出现顺序编号，并给标题加前缀
  doc.blocks = doc.blocks:walk({
    Figure = function(fig)
      local id = fig.attr.identifier
      if id == "" or kind_of(id) ~= "fig" then return fig end
      local n = register(id, "fig")
      local prefix = label("fig", n) .. "."
      -- docx 的图注来自 Image 的 caption，需同时改 Figure 与 Image
      fig.caption = prefix_caption(fig.caption, prefix)
      fig.content = fig.content:walk({
        Image = function(img)
          img.caption = pandoc.Inlines({ pandoc.Str(prefix), pandoc.Space() })
            :extend(img.caption)
          return img
        end,
      })
      return fig
    end,
    Table = function(tbl)
      local id = tbl.attr.identifier
      if id == "" or kind_of(id) ~= "tbl" then return tbl end
      local n = register(id, "tbl")
      tbl.caption = prefix_caption(tbl.caption, label("tbl", n) .. ".")
      return tbl
    end,
    Para = function(para)
      return handle_equation(para) or para
    end,
  })

  -- 第二遍：替换引用（只处理全部是图表公式的 Cite；混合引用留给 citeproc）
  doc = doc:walk({
    Cite = function(cite)
      local all_cross = true
      for _, c in ipairs(cite.citations) do
        if not (kind_of(c.id) and mapping[c.id]) then
          all_cross = false
          break
        end
      end
      if not all_cross then return nil end
      local out = pandoc.Inlines({})
      for i, c in ipairs(cite.citations) do
        if i > 1 then out:insert(pandoc.Str(", ")) end
        out:insert(pandoc.Str(label(kind_of(c.id), mapping[c.id])))
      end
      return out
    end,
  })
  doc = doc:walk({ Inlines = fix_spaces })
  return doc
end
