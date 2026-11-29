/*
 * Intel ACPI Component Architecture
 * AML/ASL+ Disassembler version 20200925 (64-bit version)
 * Copyright (c) 2000 - 2020 Intel Corporation
 *
 * Disassembling to symbolic ASL+ operators
 *
 * Disassembly of ./SSDT-RTC-82NC.aml
 *
 * Original Table Header:
 *     Signature        "SSDT"
 *     Length           0x00000052 (82)
 *     Revision         0x02
 *     Checksum         0x51
 *     OEM ID           "OC82NC"
 *     OEM Table ID     "RTC82NC"
 *     OEM Revision     0x00000001 (1)
 *     Compiler ID      "INTL"
 *     Compiler Version 0x20260408 (539362312)
 */
DefinitionBlock ("", "SSDT", 2, "OC82NC", "RTC82NC", 0x00000001)
{
    External (STAS, FieldUnitObj)

    Scope (\_SB)
    {
        Method (_INI, 0, NotSerialized)  // _INI: Initialize
        {
            If (_OSI ("Darwin"))
            {
                \STAS = One
            }
        }
    }
}
