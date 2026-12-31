<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" encoding="UTF-8" />
  <xsl:key name="student-set" match="Activity" use="Students" />
  <xsl:template match="/Activities_Timetable">
    <html><head><meta charset="UTF-8"/><title><xsl:value-of select="Institution"/> timetable</title>
      <style>body{font:14px/1.4 Arial,sans-serif;color:#202a35;margin:26px}h1{color:#17245b}h2{font-size:17px;color:#17245b;margin:20px 0 8px}p{color:#596579}.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;min-width:760px;table-layout:fixed;font-size:12px;margin-bottom:22px}th,td{border:1px solid #8c969f;padding:7px;text-align:center;vertical-align:middle}thead th{background:#e7edf2;color:#17245b}.day{width:112px;background:#f2f4f6;text-align:left}.slot{height:66px;background:#fff}.lesson{background:#edf4fa;border-left:3px solid #28749a;padding:5px;text-align:left}.lesson strong,.lesson span,.lesson small{display:block;margin:2px}.lesson span,.lesson small{font-size:11px;color:#3e4b57}@media print{body{margin:9mm}table{min-width:0;font-size:9px}th,td{padding:4px}.lesson{print-color-adjust:exact;-webkit-print-color-adjust:exact}section{break-after:page}section:last-child{break-after:auto}}</style>
    </head><body><h1><xsl:value-of select="Institution"/> timetable</h1><p>FET-style timetable view · Opened from the XML schedule export</p>
      <xsl:for-each select="Activity[generate-id() = generate-id(key('student-set', Students)[1])]">
        <xsl:sort select="Students"/><xsl:variable name="group" select="Students"/>
        <section><h2><xsl:value-of select="$group"/></h2><div class="wrap"><table><thead><tr><th>Day / Time</th>
          <xsl:for-each select="/Activities_Timetable/Timetable_Hours/Hour"><th><xsl:value-of select="."/></th></xsl:for-each>
        </tr></thead><tbody><xsl:for-each select="/Activities_Timetable/Timetable_Days/Day"><xsl:variable name="day" select="."/><tr><th class="day"><xsl:value-of select="."/></th>
          <xsl:for-each select="/Activities_Timetable/Timetable_Hours/Hour"><xsl:variable name="hour" select="."/><td class="slot">
            <xsl:for-each select="/Activities_Timetable/Activity[Day = $day and Hour = $hour and Students = $group]"><article class="lesson"><strong><xsl:value-of select="Subject"/></strong><span><xsl:value-of select="Teacher"/></span><span><xsl:value-of select="Room"/></span><small><xsl:value-of select="Duration"/> period(s) · ID <xsl:value-of select="Id"/></small></article></xsl:for-each>
            <xsl:if test="not(/Activities_Timetable/Activity[Day = $day and Hour = $hour and Students = $group])">—</xsl:if>
          </td></xsl:for-each>
        </tr></xsl:for-each></tbody></table></div></section>
      </xsl:for-each>
    </body></html>
  </xsl:template>
</xsl:stylesheet>